import asyncio
from services import chat_with_document, DOCUMENT_STORE
from dotenv import load_dotenv

async def run():
    load_dotenv()
    DOCUMENT_STORE["test_id"] = "test document context"
    try:
        res = await chat_with_document("test_id", "hi")
        print(res)
    except Exception as e:
        import traceback
        traceback.print_exc()
        print("EXCEPTION IS:", str(e))

asyncio.run(run())
