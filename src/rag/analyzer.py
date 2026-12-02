# STEP 1: Analyze the support ticket

def analyze_ticket(ticket, severity):

    text = ticket.strip().lower()

    possible_keywords = [
        "vpn",
        "network",
        "firewall",
        "authentication",
        "timeout",
        "connection",
        "dns",
        "password",
        "server",
        "email",
        "printer",
        "internet",
        "software",
        "account",
        "login"
    ]

    keywords = [
        keyword
        for keyword in possible_keywords
        if keyword in text
    ]

    return {
        "ticket_text": ticket,
        "severity": severity,
        "keywords": keywords,
        "query": text
    }
