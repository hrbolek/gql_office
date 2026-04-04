## RequestTypeGQLModel

Určuje typ požadavku, reprezentuje tedy soubour žádostí (RequestGQLModel).
Jeho rbac definuje práva přístupu pro editaci typu požadavku,

## RequestGQLModel

Je konkrétním požadavkem / žádostí.
Jeho rbac se vytváří při vzniku Requestu a vkládá se jako child struktury, se kterou je požadavek spojen (Fakulta, Studijní program apod.).
Request má historii a stav. Na základě stavu lze požadavek "posunou ve zpracování". 
Historie umožňuje rekonstrukci změn v průběhu zpracování požadavku.

Při změně stavu (životní cyklus požadavku je řízen stavovým automatem) se vytváří nový rbacobjekt, podřízený k rbacobjeku požadavku, tento drží role (spolu s nadřízenými rbacobjekty) nastavené role pro uživatele. Starý rbacobjekt zůstává spojen s DigitalSubmissionGQLModel a řídí tak přístup k vyplněným datům v historii.

## DigitalFormGQLModel

Představuje nevyplněný formulář, definuje tedy strukturu sekcí a položek v rámci "prázdného" formuláře.
Jeho rbac je pro řízení přístupu k editaci struktury formuláře (template)

Určení idček rolí pro sekce a pole formuláře pro každý stav umožňuje definovat přístupnost / autorizaci uživatele.
Pokud existuje hiearchie dovoditelná pro každý stav

- Formulář
- Sekce
- Field

potom pro posuzení autorizace pro operaci na fieldem se vezmou všechna idčka (Field, Section, Form) rolí a provede se jejich komparace pro konkrétní případ

Pokud je pro konkrétní Field nebo Section definováno pravidlo pro daný stav,
má toto pravidlo přednost před pravidlem nadřazené úrovně (Form, Section).
Prakticky to znamená, že musí být definována alespoň jedna role pro daný stav.

Není vyžadována současná přítomnost rolí z více úrovní.

Obdobně pro sekci, obdobně pro formulář.

## DigitalSubmissionGQLModel

Nese data vyplněná uživatelem, spolu s DigitalFormGQlModel definuje kompletně formulář, je možné jej převést do fyzické podoby, k tomu slouží šablona, kterou lze implicitně odvodit od DigitalFormGQLModel.

DigitalSubmissionGQLModel má sekce a fieldy, ty jsou navázány na sekce a fieldy DigitalFormGQLModel.

DigitalSubmissionGQLModel představuje aktuální stav vyplňování / sběru informací u požadavku.

rbacobject je přímo podřízeným rbacobjektu u RequestGQLModel

## StateGQLModel

Představuje stav požadavku, je k němu navázán (v určité fázi zpracování) DigitalSubmissionGQLModel.
StateGQLModel drží seznam rolí, které autorizují uživatele k operaci čtení / zápisu.

Rozhodnutí o přístupu je dáno seznamem rolí přihlášeného uživatele nad rbacobjektem vs. seznam požadovaných rolí (stačí jedna z nich).

1. vezmi rbacobject_id entity
2. projdi hierarchii nahoru
3. sesbírej všechny role uživatele (které jsou v daném okamžiku platné)
4. porovnej s požadovanými rolemi (list od ids vs. list of ids)
5. pokud existuje průnik → access granted, jinak access denied

## Posouzení role / autorizace

Pro každý rbcaobjekt existuje seznam rolí aktuálního uživatele (od kdy, do kdy, id role).
Pro každý rbacobjekt může existovat nadřízený (jen jeden).
Iterace skrz hiearchii dává k dispozici úplný seznam rolí (platných) přihlášeného uživatele.

Hiearchie rbacobjektů

1. RequestType
2. Request
3. DigitalSubmissionGQLModel

## RBAC principy

Každá entita má přiřazen právě jeden RBAC objekt (id, parent_id).

Role uživatele jsou přiřazeny k RBAC objektům a mají časovou platnost (od-do). Pokud časové okno neobsahuje serverový čas, danou rolí uživatel nedisponuje.
Používají se pouze role platné v aktuálním čase (čas serveru).

Role se dědí z nadřazených RBAC objektů až po root.
RBAC objekt bez parent_id je považován za root objekt.

## Vyhodnocení přístupu

Požadované role jsou dány:
- stavem (StateGQLModel)
- strukturou formuláře (Form → Section → Field)

Přístup je povolen, pokud existuje alespoň jedna shoda mezi:
- rolemi uživatele
- požadovanými rolemi

Pokud neexistuje žádná shoda → přístup je zamítnut.

Pokud nejsou definovány žádné požadované role → přístup je zamítnut.

Pokud rbacobjekt chybí, je přístup zamítnut.

Pokud uživatel nemá žádné role v RBAC hierarchii → přístup je zamítnut.

## Operace

Zápisové operace (update, change) jsou řízeny na úrovni jednotlivých fieldů.
Vyšší úrovně (section, submission) poskytují pouze pravidla pro čtení.

### Úroveň položka (Submission)

Hiearchie rbacobjektů poskytne platná práva uživatele, hiearchie form-[...section]-field poskytne seznam rolí pro daný stav  nutných k přístupu. Platí jak pro čtení, tak pro update (apod.).

### Úroveň sekce (Submission)

Hiearchie rbacobjektů poskytne platná práva uživatele, hiearchie form-section poskytne seznam rolí pro daný stav nutných k přístupu (čtení). Ostatní operace jsou řešeny na úrovni položky (fieldu)

### Úroveň submission

Hiearchie rbacobjektů poskytne platná práva uživatele, hiearchie form poskytne seznam rolí pro daný stav nutných k přístupu (čtení). Ostatní operace jsou řešeny na úrovni položky (fieldu)