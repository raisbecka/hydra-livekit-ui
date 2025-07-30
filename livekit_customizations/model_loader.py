"""model_loader.py manages the lifecycle of the Whisper STT model, including loading, unloading, and resource management based on app state and usage patterns."""

import os
import sys
import threading
import time
from typing import Optional
from faster_whisper import WhisperModel
from huggingface_hub import snapshot_download

_MODEL_PATH = "models/faster-whisper-large-v3-turbo-ct2/model.bin"
_MODEL_DIR = "models/faster-whisper-large-v3-turbo-ct2"
_MODEL_REPO = "deepml/faster-whisper-large-v3-turbo-ct2"

class ModelState:
    NOT_LOADED = "not_loaded"
    READY = "loaded"
    STANDBY = "standby"

class ModelManager:
    
    _model: Optional[WhisperModel] = None
    _lock = threading.Lock()
    _last_used = None
    _unload_timer = None
    _model_timeout = 15
    _polling_interval = 1
    _load_t = None
    _state = ModelState.NOT_LOADED

    @classmethod
    def _download_model(cls):
        if not os.path.exists(_MODEL_PATH):
            snapshot_download(repo_id=_MODEL_REPO, repo_type="model", local_dir=_MODEL_DIR)

    @classmethod
    def set_model_timeout(cls, timeout: int):
        cls._model_timeout = timeout
        print(f"Model timeout set to {cls._model_timeout} minutes")

    @classmethod
    def load(cls):
        def _loading_thread():
            with ModelManager._lock:
                if ModelManager._model is None:
                    ModelManager._download_model()
                    ModelManager._model = WhisperModel(
                        _MODEL_DIR,
                        device="cuda",
                        compute_type="bfloat16"
                    )
                    ModelManager._state = ModelState.READY
            ModelManager._last_used = time.time()
            ModelManager._start_unload_timer()
        cls._load_t = threading.Thread(target=_loading_thread, daemon=True)
        cls._load_t.start()
        return cls._load_t
    
    # Loads model initially in seperate thread and then enters state listening and signalling loop 
    @classmethod     
    def monitor_state(cls, callback):
        def run(callback):
            last_state = ModelManager.state()
            while True:
                model_state = ModelManager.state()
                if model_state != last_state:
                    callback(model_state)
                last_state = model_state
                time.sleep(ModelManager._polling_interval)
        threading.Thread(target=run, args=(callback,), daemon=True).start()

    @classmethod
    def get(cls):
        if not cls.is_loaded():
            if not cls._load_t or not cls._load_t.is_alive():
                cls._load_t = cls.load()
            cls._load_t.join()
        else:
            print("Model already loaded, returning existing instance")
        cls._start_unload_timer()
        return cls._model

    def unload():
        with ModelManager._lock:
            if ModelManager._model is not None:
                del ModelManager._model
                ModelManager._model = None
                ModelManager._state = ModelState.STANDBY
            if ModelManager._unload_timer:
                ModelManager._unload_timer.cancel()
                ModelManager._unload_timer = None

    @classmethod
    def _start_unload_timer(cls):
        with cls._lock:
            if cls._unload_timer:
                cls._unload_timer.cancel()
            print("Unloading in {} minutes if idle".format(cls._model_timeout), flush=True)
            cls._unload_timer = threading.Timer(cls._model_timeout * 60, cls.unload)
            cls._unload_timer.daemon = True
            cls._unload_timer.start()

    @classmethod
    def state(cls):
        with cls._lock:
            return cls._state

    @classmethod
    def is_loaded(cls):
        with cls._lock:
            return cls._model is not None
