import yaml

class Config:

    with open("config.yaml", "r") as f:
        cfg = yaml.safe_load(f)

    INPUT = cfg["input"]
    OUTPUT = cfg["output"]
    PROCESSING = cfg["processing"]
    PARSERS = cfg["parsers"]
    LOGGING = cfg["logging"]
    ERROR = cfg["error_handling"]

    TEMP_DIR = cfg["temp_dir"]