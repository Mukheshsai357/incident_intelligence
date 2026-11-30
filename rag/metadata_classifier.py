CATEGORY_RULES = {
    "VPN / Remote Access": [
        "vpn",
        "remote access",
        "vpn gateway",
        "vpn connection",
        "mfa",
        "company vpn",
        "remote office vpn"
    ],

    "DNS / Name Resolution": [
        "dns",
        "nslookup",
        "hostname",
        "name resolution",
        "dns cache",
        "websites using their names",
        "website names",
        "domain name resolution"
    ],

    "DHCP / IP Addressing": [
        "dhcp",
        "169.254",
        "apipa",
        "ip address",
        "ip lease",
        "not receiving an ip",
        "automatic private ip",
        "no ip address"
    ],

    "Windows Domain Authentication": [
        "active directory",
        "domain authentication",
        "domain controller",
        "kerberos",
        "account lockout",
        "domain account",
        "account keeps getting locked",
        "cannot log in to my company domain"
    ]
}


def classify_query(question: str):

    question = question.lower()

    for subcategory, keywords in CATEGORY_RULES.items():

        for keyword in keywords:

            if keyword in question:

                category = (
                    "Identity and Access"
                    if subcategory == "Windows Domain Authentication"
                    else "Network"
                )

                return {
                    "category": category,
                    "subcategory": subcategory
                }

    return {
        "category": None,
        "subcategory": None
    }

if __name__ == "__main__":

    questions = [
    "I cannot access websites using their names",
    "My laptop is showing 169.254 IP address",
    "My domain account keeps getting locked",
    "I cannot connect to the remote office network",
    "My internet is not working",
    "I cannot access the company VPN"
]

    for question in questions:
        print(question)
        print(classify_query(question))
        print()