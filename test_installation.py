from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

def main():
    import dotenv, streamlit
    from config.settings import GOOGLE_MODEL, PROJECT_ROOT
    from core.orchestrator import ChatbotOrchestrator
    from memory.memory_manager import MemoryManager
    from tools.calculator import calculate
    assert PROJECT_ROOT == ROOT, (PROJECT_ROOT, ROOT)
    assert GOOGLE_MODEL, "GOOGLE_MODEL is empty"
    assert calculate("calculate 12 * 3") == 36
    assert calculate("calc (10 + 2) / 3") == 4
    memory = MemoryManager(limit=4)
    memory.remember("user", "hello")
    memory.remember("assistant", "hi")
    assert len(memory.context()) == 2
    memory.clear()
    assert memory.context() == []
    bot = ChatbotOrchestrator()
    assert "36" in bot.run("calculate 12 * 3")
    print("[OK] Python imports and Gemini configuration")
    print("[OK] Calculator")
    print("[OK] Conversation memory")
    print("[OK] Orchestrator")
    print("[OK] Installed versions: streamlit", streamlit.__version__)
    print("STAGE 1 LOCAL TESTS PASSED (no live API call was made)")

if __name__ == "__main__":
    main()
