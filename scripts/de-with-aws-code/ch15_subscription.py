"""Глава 15: поиск в каталоге и подписка на data product (как в Amazon DataZone).

Не запускается в AWS: здесь только логика процесса на обычном Python.
"""
from dataclasses import dataclass, field


@dataclass
class Asset:
    table: str            # техническое имя в Glue Data Catalog
    business_name: str    # имя, которое добавил владелец
    description: str
    owner: str
    managed_by_lf: bool   # права управляются через Lake Formation?
    published: bool = False


@dataclass
class Request:
    asset: Asset
    project: str
    reason: str
    status: str = "PENDING"
    log: list = field(default_factory=list)


catalog = [
    Asset("film_category", "Movie listings with category",
          "Список всех фильмов с жанром и категорией", "film-catalog-team", False, True),
    Asset("films_internal", "Draft films", "Черновые данные", "film-catalog-team", True, False),
]


def search(text):
    words = text.lower().split()
    return [a for a in catalog if a.published
            and any(w in (a.business_name + " " + a.description).lower() for w in words)]


def approve(req, approver):
    req.status = "APPROVED"
    if req.asset.managed_by_lf:
        req.log.append(f"{approver} одобрил; DataZone выдал доступ через Lake Formation автоматически")
    else:
        req.log.append(f"{approver} одобрил; актив unmanaged: права нужно выдать вручную (IAM-политики)")


print("поиск по запросу 'movie genre':", [a.business_name for a in search("movie genre")])
print("поиск по техническому имени 'film_category':", [a.business_name for a in search("film_category")])
print("черновик виден в каталоге:", any(a.table == "films_internal" for a in search("draft films")))

found = search("movie genre")[0]
req = Request(found, "marketing-team-analysis", "Нужна таблица для маркетингового проекта")
approve(req, "film-catalog-team-admin")
print(req.status, "-", req.log[0])

found.managed_by_lf = True
req2 = Request(found, "marketing-team-analysis", "Повторная заявка")
approve(req2, "film-catalog-team-admin")
print(req2.status, "-", req2.log[0])
