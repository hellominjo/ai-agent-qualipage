import asyncio
import sys
import uvicorn


async def main():

    config = uvicorn.Config(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=False,
        workers=1,
        loop="asyncio",
    )

    server = uvicorn.Server(config)

    await server.serve()


if __name__ == "__main__":

    if sys.platform == "win32":

        with asyncio.Runner(
            loop_factory=asyncio.ProactorEventLoop
        ) as runner:

            runner.run(main())

    else:
        asyncio.run(main())