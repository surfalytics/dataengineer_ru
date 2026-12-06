import fnmatch
import ipaddress
import json

POLICY = json.loads("""
{
  "Version": "2012-10-17",
  "Statement": [
    {"Effect": "Allow", "Action": ["s3:ListBucket"],
     "Resource": "arn:aws:s3:::de-landing-zone"},
    {"Effect": "Allow", "Action": ["s3:GetObject"],
     "Resource": ["arn:aws:s3:::de-landing-zone/*"],
     "Condition": {"IpAddress": {"aws:SourceIp": ["12.13.15.16/32", "45.44.43.42/32"]}}}
  ]
}
""")


def as_list(x):
    return x if isinstance(x, list) else [x]


def is_allowed(policy, action, resource, source_ip):
    allowed = False  # по умолчанию всё запрещено (implicit deny)
    for st in policy["Statement"]:
        if not any(fnmatch.fnmatchcase(action, a) for a in as_list(st["Action"])):
            continue
        if not any(fnmatch.fnmatchcase(resource, r) for r in as_list(st["Resource"])):
            continue
        nets = st.get("Condition", {}).get("IpAddress", {}).get("aws:SourceIp")
        if nets and not any(ipaddress.ip_address(source_ip) in ipaddress.ip_network(n) for n in nets):
            continue
        if st["Effect"] == "Deny":
            return False  # явный запрет сильнее любого Allow
        allowed = True
    return allowed


B = "arn:aws:s3:::de-landing-zone"
ME, OTHER = "12.13.15.16", "8.8.8.8"
tests = [
    ("s3:ListBucket", B, ME),
    ("s3:GetObject", B + "/2024/orders.csv", ME),
    ("s3:GetObject", B + "/2024/orders.csv", OTHER),
    ("s3:PutObject", B + "/2024/orders.csv", ME),
    ("s3:GetObject", "arn:aws:s3:::de-curated-zone/x.csv", ME),
]
for action, resource, ip in tests:
    print("Allow" if is_allowed(POLICY, action, resource, ip) else "Deny ", action, resource.split(":::")[1], ip)
