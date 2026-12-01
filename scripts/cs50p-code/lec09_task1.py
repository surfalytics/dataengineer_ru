def unique_domains(emails):
    domains = set()
    for email in emails:
        domains.add(email.strip().split("@")[1].lower())
    return sorted(domains)


emails = [
    "ada@example.com",
    "bob@Example.com",
    "eve@data.org",
    "ann@data.org ",
    "tom@mail.ru",
]
print(unique_domains(emails))
