from collections import defaultdict

class VendorDiscovery:

    def discover(self, emails):

        vendors = defaultdict(list)

        for email in emails:

            domain = email.sender.split("@")[-1].lower()

            vendors[domain].append(email)

        return vendors