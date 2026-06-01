import os
import json
import logging
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

class MemoryManager:
    """
    Handles AI memory management. Integrates with Mem0 Cloud if an API key is present;
    otherwise falls back to a clean local JSON memory store to prevent execution failure.
    """
    def __init__(self, memory_file="data/agent_memory.json"):
        self.api_key = os.getenv("MEM0_API_KEY")
        self.memory_file = memory_file
        self.use_mem0_cloud = False
        
        if self.api_key:
            try:
                from mem0 import Memory
                # Initialize cloud memory client
                self.memory = Memory(api_key=self.api_key)
                self.use_mem0_cloud = True
                logging.info("Mem0 Cloud client initialized successfully.")
            except ImportError:
                logging.warning("mem0ai library is not installed or import failed. Falling back to local store.")
            except Exception as e:
                logging.warning(f"Failed to initialize Mem0 Cloud client: {e}. Falling back to local store.")
        
        if not self.use_mem0_cloud:
            logging.info("Using local simulated Memory (JSON File database).")
            self.local_db = {}
            self._load_local_db()

    def _load_local_db(self):
        """Loads memory from local JSON file if exists."""
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, "r") as f:
                    self.local_db = json.load(f)
            except Exception as e:
                logging.error(f"Error loading local memory file: {e}")
                self.local_db = {}
        else:
            # Ensure directories exist
            os.makedirs(os.path.dirname(self.memory_file), exist_ok=True)
            self.local_db = {}

    def _save_local_db(self):
        """Saves local database to JSON file."""
        try:
            with open(self.memory_file, "w") as f:
                json.dump(self.local_db, f, indent=4)
        except Exception as e:
            logging.error(f"Error saving local memory file: {e}")

    def add_memory(self, user_id: str, memory_text: str, metadata: dict = None):
        """
        Add a piece of memory for a specific user ID or cohort segment.
        """
        if self.use_mem0_cloud:
            try:
                self.memory.add(memory_text, user_id=user_id, metadata=metadata or {})
                logging.info(f"Added cloud memory for user {user_id}.")
            except Exception as e:
                logging.error(f"Cloud memory add failed: {e}. Writing to local database instead.")
                self._add_local_memory(user_id, memory_text, metadata)
        else:
            self._add_local_memory(user_id, memory_text, metadata)

    def _add_local_memory(self, user_id: str, memory_text: str, metadata: dict = None):
        if user_id not in self.local_db:
            self.local_db[user_id] = []
        self.local_db[user_id].append({
            "memory": memory_text,
            "metadata": metadata or {}
        })
        self._save_local_db()
        logging.info(f"Added local memory for user {user_id}.")

    def get_memories(self, user_id: str) -> list:
        """
        Retrieve all memories stored for a user/cohort.
        """
        if self.use_mem0_cloud:
            try:
                memories = self.memory.get_all(user_id=user_id)
                # Parse to consistent list format
                return [m.get("memory") for m in memories]
            except Exception as e:
                logging.error(f"Cloud memory retrieval failed: {e}. Fetching from local store.")
                return self._get_local_memories(user_id)
        else:
            return self._get_local_memories(user_id)

    def _get_local_memories(self, user_id: str) -> list:
        if user_id in self.local_db:
            return [m["memory"] for m in self.local_db[user_id]]
        return []

    def search_memories(self, user_id: str, query: str) -> str:
        """
        Searches memory database and returns context string of relevant matches.
        """
        memories = self.get_memories(user_id)
        if not memories:
            return ""
        
        # Simple local keyword matching for local fallback; cloud mem0 does semantic search
        if self.use_mem0_cloud:
            try:
                results = self.memory.search(query, user_id=user_id)
                return "\n".join([r.get("memory") for r in results])
            except Exception as e:
                logging.error(f"Cloud search failed: {e}. Falling back to keyword filter.")
        
        # Simple substring search
        query_words = query.lower().split()
        matched = []
        for m in memories:
            score = sum(1 for word in query_words if word in m.lower())
            if score > 0 or not query_words:
                matched.append(m)
        
        return "\n".join(matched)
