import os,random
from datetime import datetime, timedelta, timezone
import psycopg 
from dotenv import load_dotenv 
from faker import Faker

load_dotenv();
fake=Faker();
random.seed(42)
START=datetime.now(timezone.utc)-timedelta(days=30)
PROVIDER={"email":"ses","sms":"twilio","push":"fcm"}
SMS_OUTAGE=(START+timedelta(days=12),START+timedelta(days=12,hours=3))
BAD_TENANT,BAD_TPL= 7,"promo_v2"

BOUNCE_DAY=START+timedelta(days=25)


def outcome(ch,tenant,tpl,ts):
    if ch=='sms' and SMS_OUTAGE[0]<=ts <SMS_OUTAGE[1]:
        return "failed","PROVIDER_TIMEOUT",random.randint(5000,30000)
    if tenant==BAD_TENANT and tpl==BAD_TPL:
        return "failed","TEMPLATE_RENDER_ERROR",50
    if ch=='email' and BOUNCE_DAY<=ts<BOUNCE_DAY+timedelta(days=1) and random.random()<0.4:
        return "bounced","HARD_BOUNCE",300
    if random.random()<0.02 : #normal background noise
        return "failed",random.choice(["RATE_LIMITED","INVALID_TOKEN"]),800

    return "delivered",None, random.randint(100,2000)

TEMPLATES=["welcome","otp","order_update","promo_v2","password_reset"]
N_TENANTS, USERS_PER_TENANT, N_NOTIFICATIONS = 20,25,50_000

def main():
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn, conn.cursor() as cur:
        # 1. Start clean, so the script can be re-run safely
        cur.execute("TRUNCATE delivery_events, notifications, incidents, users, tenants RESTART IDENTITY CASCADE")

        # 2. Tenants
        with cur.copy("COPY tenants (id,name,plan) FROM STDIN") as cp:
            for t in range(1,N_TENANTS+1):
                cp.write_row((t,fake.company(),random.choice(["free","pro","enterprise"])))

        # 3. Users, remembering which user belongs to which tenant
        users_by_tenant, uid={},0

        with cur.copy("COPY users (id,tenant_id,email,phone,push_token) FROM STDIN") as cp:
            for t in range(1,N_TENANTS+1):
                users_by_tenant[t]=[]
                for _ in range(USERS_PER_TENANT):
                    uid+=1
                    users_by_tenant[t].append(uid)
                    cp.write_row((uid,t,fake.email(),fake.phone_number(),fake.uuid4()))
        
        # 4. Build notifications + 2 events each, in memory
        notifs, events = [], []
        for nid in range(1, N_NOTIFICATIONS + 1):
            t = random.randint(1, N_TENANTS)
            u = random.choice(users_by_tenant[t])
            ch = random.choices(["email", "sms", "push"], weights=[5, 2, 3])[0]
            tpl = random.choice(TEMPLATES)
            ts = START + timedelta(seconds=random.randint(0, 30 * 24 * 3600))
            notifs.append((nid, t, u, ch, tpl, ts))

            status, err, lat = outcome(ch, t, tpl, ts)
            events.append((nid, "sent", PROVIDER[ch], None, None, ts))
            events.append((nid, status, PROVIDER[ch], err, lat, ts + timedelta(milliseconds=lat)))

        # 5. Bulk insert with COPY
        with cur.copy("COPY notifications (id, tenant_id, user_id, channel, template, created_at) FROM STDIN") as cp:
            for r in notifs:
                cp.write_row(r)
        with cur.copy("COPY delivery_events (notification_id, status, provider, error_code, latency_ms, occurred_at) FROM STDIN") as cp:
            for r in events:
                cp.write_row(r)

        # 6. Move the ID counters past the IDs we set by hand
        for tbl in ["tenants", "users", "notifications"]:
            cur.execute(f"SELECT setval(pg_get_serial_sequence('{tbl}', 'id'), (SELECT max(id) FROM {tbl}))")

        # 7. Record the 3 planted incidents
        cur.executemany(
            "INSERT INTO incidents (tenant_id, title, severity, started_at, resolved_at) VALUES (%s, %s, %s, %s, %s)",
            [
                (None, "Twilio SMS outage", "high", *SMS_OUTAGE),
                (BAD_TENANT, "promo_v2 template render failures", "medium", START, None),
                (None, "Email hard-bounce spike", "medium", BOUNCE_DAY, BOUNCE_DAY + timedelta(days=1)),
            ],
        )

    print(f"Done: {N_NOTIFICATIONS} notifications, {len(events)} events")


if __name__ == "__main__":
    main()            