from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse

app = FastAPI()

connections = {}

html = """
<!DOCTYPE html>
<html>
<head>
    <title>Simple Chat</title>
</head>
<body>

<h2>Чат</h2>

<input id="user_id" placeholder="Твой ID">
<button onclick="connect()">Подключиться</button>

<br><br>

<input id="to" placeholder="Кому (id)">
<input id="msg" placeholder="Сообщение">
<button onclick="send()">Отправить</button>

<ul id="chat"></ul>

<script>
let ws;

function connect() {
    let user_id = document.getElementById("user_id").value;
    ws = new WebSocket(`ws://localhost:8000/ws/${user_id}`);

    ws.onmessage = function(event) {
        let li = document.createElement("li");
        li.innerText = event.data;
        document.getElementById("chat").appendChild(li);
    };
}

function send() {
    let to = document.getElementById("to").value;
    let msg = document.getElementById("msg").value;

    ws.send(to + ":" + msg);
}
</script>

</body>
</html>
"""



@app.get("/")
def get():
    return HTMLResponse(html)


@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int):
    await websocket.accept()

    connections[user_id] = websocket

    try:
        while True:
            data = await websocket.receive_text()

            to_id, text = data.split(":", 1)
            to_id = int(to_id)

            if to_id in connections:
                await connections[to_id].send_text(
                    f"User {user_id}: {text}"
                )

    except WebSocketDisconnect:
        del connections[user_id]