
import os
import json
import urllib.request
import urllib.parse
import urllib.error
import hashlib

HEADERS = {"User-Agent": "GamingHubBot/1.0"}

WEBHOOKS = {
    "free": os.getenv("DISCORD_FREE_GAMES"),
    "pc": os.getenv("DISCORD_PC_OFFERS"),
    "console": os.getenv("DISCORD_CONSOLE_OFFERS"),
    "wow": os.getenv("DISCORD_WOW_NEWS"),
    "upcoming": os.getenv("DISCORD_UPCOMING_GAMES"),
}

def get_json(url):
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))

def publish(channel, title, description, url, image=None):
    webhook = WEBHOOKS.get(channel)

    if not webhook:
        print(f"Webhook lipsa: {channel}")
        return

    embed = {
        "title": title[:250],
        "description": description[:4000],
        "url": url,
        "color": 5763719,
        "footer": {"text": "Gaming Hub Bot"}
    }

    if image:
        embed["thumbnail"] = {"url": image}

    payload = {"embeds": [embed]}
    data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(
        webhook,
        data=data,
        headers={
            **HEADERS,
            "Content-Type": "application/json"
        },
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        print(f"Publicat: {title} ({response.status})")

def get_free_games():
    print("Verific jocurile gratuite...")

    url = "https://www.gamerpower.com/api/giveaways?type=game"
    games = get_json(url)

    if not isinstance(games, list):
        print("Raspuns GamerPower neasteptat.")
        return

    for game in games:
        platforms = game.get("platforms", "").lower()

        if not any(x in platforms for x in [
            "pc", "steam", "epic games store", "gog",
            "itch.io", "drm-free"
        ]):
            continue

        title = game.get("title", "Joc gratuit")
        description = game.get("description", "")
        worth = game.get("worth", "Nespecificat")
        end_date = game.get("end_date", "Nespecificat")

        details = (
            f"**Valoare normala:** {worth}\n"
            f"**Platforme:** {game.get('platforms', 'PC')}\n"
            f"**Expira:** {end_date}\n\n"
            f"{description}\n\n"
            f"Sursa: [GamerPower](https://www.gamerpower.com/)"
        )

        link = (
            game.get("open_giveaway_url")
            or game.get("gamerpower_url")
            or "https://www.gamerpower.com/"
        )

        publish(
            "free",
            title,
            details,
            link,
            game.get("thumbnail")
        )

def get_pc_offers():
    print("Verific reducerile PC...")

    params = urllib.parse.urlencode({
        "pageSize": 20,
        "sortBy": "Recent",
        "onSale": 1,
        "upperPrice": 15
    })

    url = f"https://www.cheapshark.com/api/1.0/deals?{params}"
    deals = get_json(url)

    for deal in deals:
        title = deal.get("title", "Joc PC")
        old_price = deal.get("normalPrice", "N/A")
        new_price = deal.get("salePrice", "N/A")
        savings = float(deal.get("savings", 0))

        description = (
            f"**Pret initial:** {old_price} USD\n"
            f"**Pret redus:** {new_price} USD\n"
            f"**Reducere:** {savings:.0f}%\n\n"
            f"Sursa: CheapShark"
        )

        deal_id = deal.get("dealID", "")
        link = (
            "https://www.cheapshark.com/redirect?dealID="
            + urllib.parse.quote(deal_id)
        )

        publish(
            "pc",
            title,
            description,
            link,
            deal.get("thumb")
        )

def main():
    print("Gaming Hub Bot pornit.")

    tasks = [
        ("jocuri gratuite", get_free_games),
        ("oferte PC", get_pc_offers),
    ]

    for name, task in tasks:
        try:
            task()
        except Exception as error:
            print(f"Eroare {name}: {error}")

    print("Verificarea s-a incheiat.")

if __name__ == "__main__":
    main()
