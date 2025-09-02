import requests

class RickAndMortyAPI:
    BASE_URL = "https://rickandmortyapi.com/api"

    def get_character(self, character_id: int):
        url = f"{self.BASE_URL}/character/{character_id}"
        response = requests.get(url)
        return response.json()

    def get_episode(self, episode_id: int):
        url = f"{self.BASE_URL}/episode/{episode_id}"
        response = requests.get(url)
        return response.json()

    def get_location(self, location_id: int):
        url = f"{self.BASE_URL}/location/{location_id}"
        response = requests.get(url)
        return response.json()


if __name__ == "__main__":
    api = RickAndMortyAPI()
    # Testando alguns métodos
    print("=== Personagem ===")
    print(api.get_character(1))   # Rick Sanchez

    print("\n=== Episódio ===")
    print(api.get_episode(1))     # Pilot

    print("\n=== Local ===")
    print(api.get_location(1))    # Earth (C-137)

