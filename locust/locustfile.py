import asyncio
import httpx
import uuid

from locust import HttpUser, task, between
# Import vaší existující asynchronní funkce
# Pokud je v jiném souboru, ujistěte se, že spouštíte locust z kořene projektu
# from src.auth import get_async_cookies 

# Simulace vaší asynchronní funkce pro přípravu cookies

host = "http://localhost:8001"
login_host = "http://localhost:33001"
base_url = f"{host}/gql"  # upravte podle potřeby, pokud máte jinou strukturu URL pro GraphQL endpoint  
username = "john.newbie@world.com"
password = "john.newbie@world.com"
def get_async_cookies(login_host=login_host, username=username, password=password) -> str:
    print(f"Getting async cookies for user {username} from {login_host}")
    with httpx.Client(follow_redirects=False) as client:
        # 1) získání key
        print(f"Requesting login key from {login_host}/oauth/login3")
        r = client.get(f"{login_host}/oauth/login3")
        print(f"Received response for login key: {r.status_code}, {r.text}")
        r.raise_for_status()
        key = r.json()["key"]
        print(f"Obtained login key: {key}")

        # 2) login
        print(f"Attempting login for user {username} from {login_host}/oauth/login3")
        r = client.post(
            f"{login_host}/oauth/login3",
            json={
                "username": username,
                "password": password,
                "key": key
            }
        )
        r.raise_for_status()

        token = r.json()["token"]
        print(f"Obtained auth token: {token}")
        # server používá cookie "authorization"
        return {"authorization": token}

query = """
{
  digitalFormPage {
    __typename
    id
    name
    sections {
      __typename
      id
      name
      fields {
        __typename
        id
        name
        permissions {
          __typename
          id
          stateId
          formFieldId
          roleTypeId
          operationId
          roleType {
            __typename
            id
          }
        }
      }
      permissions {
        __typename
        id
        stateId
        formSectionId
        roleTypeId
        operationId
        roleType {
          __typename
          id
        }
      }
    }
    permissions {
      __typename
      id
      stateId
      formId
      roleTypeId
      operationId
      roleType {
        __typename
        id
      }
    }
    rbacobjectId
  }
  digitalFormSubmissionPage {
    __typename
    id
    value
    sections {
      __typename
      fields {
        __typename
        id
        value
      }
    }
    rbacobjectId
  }
}"""

query = """
{
  eventPage {
    __typename
    id
    name
    startdate
    enddate
  }
}
"""
class GqlUser(HttpUser):
    wait_time = between(1, 5)
    host = f"{host}"  # základní URL pro všechny requesty, např. "http://localhost:8001"

    def on_start(self):
        """Spustí se jednou pro každého virtuálního uživatele při startu."""
        # Locust běží na gevent (synchronní), proto musíme async funkci spustit přes event loop
        cookies = get_async_cookies()
        
        # Nastavení cookies pro všechny budoucí requesty tohoto uživatele
        self.client.cookies.update(cookies)

    @task
    def post_graphql(self):
        # Request automaticky odešle cookies nastavené v on_start
        self.client.post("/gql", json={"query": query}, name="GQL: digitalFormPage")

    @task(3)
    def insert_event(self):
        new_event_payload = {
            "id": uuid.uuid4(),
            "name": "test_event",
            "mastereventId": "3e52a301-caad-46ba-8fe6-1a7e2f370866",
            "startDate": "2024-01-01T08:00:00",
            "endDate": "2024-01-01T09:30:00",
        }
        new_event_query = """
mutation eventInsert($mastereventId: UUID!, $name: String, $nameEn: String, $description: String, $startDate: DateTime, $endDate: DateTime, $id: UUID, $subevents: [EventInsertGQLModel!]) {
  eventInsert(event: {mastereventId: $mastereventId, name: $name, nameEn: $nameEn, description: $description, startDate: $startDate, endDate: $endDate, id: $id, subevents: $subevents}) {
    ... on EventGQLModel { ...Event }
    ... on EventGQLModelInsertError { 
        __typename
        Entity {
            ...Event
        }
        msg
        failed
        code
        location
        input
        }
    }
  }
}

fragment Event on EventGQLModel {
  __typename
  id
  lastchange
  created
  createdbyId
  changedbyId
  rbacobjectId
  path
  name
  nameEn
  description
  startdate
  enddate
  duration_raw
  valid
  place
  facilityId
  mastereventId
  subevents {
    __typename
    id
    name
  }
  typeId
  type {
    id
    name
  }

}
"""
        self.client.post(
            "/gql", 
            json={
                "query": new_event_query, 
                "variables": new_event_payload
            }, 
            name="GQL: eventInsert"
        )