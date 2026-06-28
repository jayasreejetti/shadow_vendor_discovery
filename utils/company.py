def company_name(domain):

    root = domain.split(".")[0]

    return root.replace("-", " ").title()