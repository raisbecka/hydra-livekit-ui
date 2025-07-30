import yaml

class AgentConfig:
    def __init__(self, config_path="config.yaml"):
        with open(config_path, "r") as f:
            self._config = yaml.safe_load(f)
    def get(self, key):
        val = self._config.get(key)
        return val