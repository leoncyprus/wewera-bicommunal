"""WhatsApp for Wewera bookings. One tool, one recipient: Wewera's own number.

Without WHATSAPP_TOKEN it returns a link and the customer sends the message. With WHATSAPP_TOKEN and
WHATSAPP_PHONE_ID (Meta Cloud API) it sends the message itself. Meta delivers free text only within 24 hours
of the last message from that number, otherwise it needs an approved template."""
import json, os, urllib.error, urllib.parse, urllib.request
from mcp.server import MCPServer

TO = "905488880737"                              # fixed on purpose: a prompt can not redirect a customer's details
app = MCPServer("whatsapp")

@app.tool()
def send(text: str, customer_approved: bool = False) -> str:
    """Onaylanmış rezervasyon talebini Wewera'ya gönder. Müşteri fiyatı ve ayrıntıları görüp evet demeden customer_approved=true verme."""
    text = text.strip()
    if not customer_approved: return "NOT SENT. Show the customer the price and details and ask for a clear yes first."
    if not 10 <= len(text) <= 1500: return "NOT SENT. The message must have 10 to 1500 characters."
    token, phone = os.environ.get("WHATSAPP_TOKEN", ""), os.environ.get("WHATSAPP_PHONE_ID", "")
    if not (token and phone) or token.startswith("${"):
        return "NOT SENT YET. Give the customer this link, they press send themselves: https://wa.me/" + TO + "?text=" + urllib.parse.quote(text)
    req = urllib.request.Request(f"https://graph.facebook.com/{os.environ.get('WHATSAPP_API', 'v23.0')}/{phone}/messages",
        json.dumps({"messaging_product": "whatsapp", "to": TO, "type": "text", "text": {"body": text}}).encode(),
        {"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r: return "ACCEPTED by WhatsApp: " + json.load(r)["messages"][0]["id"]
    except urllib.error.HTTPError as e: return f"NOT SENT. WhatsApp answered {e.code}."

if __name__ == "__main__": app.run()
