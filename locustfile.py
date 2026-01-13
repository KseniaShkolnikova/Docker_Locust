from faker import Faker
import random
from locust import HttpUser, task, SequentialTaskSet, TaskSet, constant_throughput

fake = Faker("ru_RU")

class Classes(SequentialTaskSet):
    @task
    def create_class(self):
        class_data = {
            "trainer_id": fake.random_int(1, 6),
            "name": fake.word(),
            "description": fake.text(max_nb_chars=30),
            "starttime": fake.date_time().strftime("%Y-%m-%dT%H:%M:%S+03:00"),
            "endtime": fake.date_time().strftime("%Y-%m-%dT%H:%M:%S+03:00"),
            "maxclient": fake.random_int(2, 10),
            "price": f"{fake.random_int(100, 10000)}.00",
            "is_active": True
        }
        
        response = self.client.post("/api/classes/", data=class_data)
        self.created_class_id = response.json()['id']

    @task
    def order_class(self):
        ordert_data = {
            "class_id_id": self.created_class_id,
            "user_id": fake.random_int(1, 6),
            "amount": 1,
            "is_active": True
        }
        self.client.post("/api/class-client/", data=ordert_data)
        self.interrupt()


class GetUser(TaskSet):
    
    @task(5)
    def view_classes(self):
        self.client.get("/api/classes/")
    
    @task(5)
    def view_subscriptions(self):
        self.client.get("/api/subscription-types/")
    
    @task(1)
    def update_trainer_specialization(self):
        id = random.randint(1, 18)
        update_data = {
            "specialization": random.choice(["Баскетбол", "Гимнастика", "Йога", "Тренажерный зал", "Футбол", "Плавание"])
        }
        self.client.patch(f"/api/trainer-specializations/{id}/", data=update_data)

class WebsiteUser(HttpUser):
    wait_time = constant_throughput(2)
    tasks = [GetUser,Classes]