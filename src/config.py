import os
import json
import uuid
from .constants import DEFAULT_MODEL, HotkeyMode
from . import constants

CONFIG_FILE = os.path.join(os.path.join(os.getenv("APPDATA", "."), "Murmur"), "config.json")
CONFIG_DIR = os.path.join(os.getenv("APPDATA", "."), "Murmur")

def get_config_path():
    default_path = os.path.join(os.path.join(os.getenv("APPDATA", "."), "Murmur"), "config.json")
    if CONFIG_FILE != default_path:
        return CONFIG_FILE
    if constants.CONFIG_FILE != default_path:
        return constants.CONFIG_FILE
    return CONFIG_FILE

def get_config_dir():
    default_dir = os.path.join(os.getenv("APPDATA", "."), "Murmur")
    if CONFIG_DIR != default_dir:
        return CONFIG_DIR
    if constants.CONFIG_DIR != default_dir:
        return constants.CONFIG_DIR
    return CONFIG_DIR

_DEFAULT_CONFIG = {
    "user_name": "",
    "api_key": "",
    "hotkey": "f9",
    "hotkey_mode": HotkeyMode.HOLD.value,
    "cleanup_enabled": True,
    "selected_model": DEFAULT_MODEL,
    "custom_model": "",
    "onboarding_complete": False,
    "input_device": "Default",
    "history": []
}

_current_config = {}

import copy

def load() -> dict:
    global _current_config
    config_file = get_config_path()
    if not os.path.exists(config_file):
        _current_config = copy.deepcopy(_DEFAULT_CONFIG)
        save(_current_config)
        return _current_config

    try:
        with open(config_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            _current_config = copy.deepcopy(_DEFAULT_CONFIG)
            _current_config.update(data)
            return _current_config
    except Exception as e:
        print(f"Error loading config: {e}")
        _current_config = copy.deepcopy(_DEFAULT_CONFIG)
        return _current_config

def save(config: dict = None):
    global _current_config
    if config is not None:
        _current_config = config
        
    config_dir = get_config_dir()
    config_file = get_config_path()
    os.makedirs(config_dir, exist_ok=True)
    temp_file = config_file + ".tmp"
    try:
        with open(temp_file, "w", encoding="utf-8") as f:
            json.dump(_current_config, f, indent=2)
        os.replace(temp_file, config_file)
    except Exception as e:
        print(f"Error saving config: {e}")

def get(key: str, default=None):
    if not _current_config:
        load()
    return _current_config.get(key, default)

def set_val(key: str, value):
    if not _current_config:
        load()
    _current_config[key] = value
    save()

def add_history(entry: dict):
    if not _current_config:
        load()
    
    if "id" not in entry:
        entry["id"] = str(uuid.uuid4())
        
    history = _current_config.get("history", [])
    history.insert(0, entry) # Prepend
    
    # Cap at 500 items
    if len(history) > 500:
        history = history[:500]
        
    _current_config["history"] = history
    save()

def is_first_run() -> bool:
    return not get("onboarding_complete", False)
