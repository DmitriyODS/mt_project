from json import load, dump
from os import makedirs
from os import path


class Json:
    "Work on json"
    def __init__(self, config_path='config.json'):
        self.config_path = path.join('app', config_path)
        self.users_configs_path = 'config'

    def get_path(self, user_id):
        return path.join(self.users_configs_path, f"{user_id}.json")

    def check_dir(self):
        makedirs("app", exist_ok=True)
        makedirs("config", exist_ok=True)

    def check_config(self):
        default_config = {
            "site_name": "Error Config",
            "site_slogan": "Check config dir",
            "year": "2026",
            "site_version": "Error",
            "site_versive_info": "config",
            "secret_key": "error"
        }
        self.check_dir()

        if not path.exists(self.config_path):
            with open(self.config_path, 'w', encoding='utf-8') as file:
                dump(default_config, file, indent=4, ensure_ascii=False)
            return default_config

    def read_config(self):
        self.check_config()
        with open(self.config_path, mode='r', encoding='utf-8') as file:
            return load(file)

    def update_config(self, key, value):
        config = self.read_config()
        config[key] = value
        self.write_config(config)

    def write_config(self, write):
        self.check_config()
        with open(self.config_path, mode='w', encoding='utf=8') as file:
            dump(write, file, indent=4, ensure_ascii=False)

    def create_user_config(self, user_id):
        user_config_path = path.join(self.users_configs_path, str(user_id) + '.json')

        if not path.exists(user_config_path):
            default_data = {}
            with open(user_config_path, 'w', encoding='utf-8') as f:
                dump(default_data, f, indent=4, ensure_ascii=False)
            return default_data

    def update_user_config(self, user_id):
        self.create_user_config(user_id)
        user_config_path = path.join(self.users_configs_path, str(user_id) + '.json')
        print(user_config_path)
        with open(user_config_path, mode='r', encoding='utf-8') as file:
            return load(file)

    def open_user_config(self, user_id):
        self.create_user_config(user_id)
        user_config_path = path.join(self.users_configs_path, str(user_id) + '.json')
        print(user_config_path)
        with open(user_config_path, mode='r', encoding='utf-8') as file:
            return load(file)
