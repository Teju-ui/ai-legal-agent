import asyncio
import os
from services import chat_with_document

async def test():
    try:
        # Mocking documents store memory
        from services import DOCUMENT_STORE
        DOCUMENT_STORE["test_id"] = "This is a document."
        res = await chat_with_document("test_id", "what is this document about?")
        print("Success:", res)
    except Exception as e:
        print("Exception caught:", e)
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    print("API KEY IS:", os.environ.get("GROQ_API_KEY"))
    asyncio.run(test())
