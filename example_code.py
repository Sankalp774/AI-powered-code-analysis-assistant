# Example Python code with intentional issues
# This file is meant to be analyzed by the AI Code Refactoring Assistant

def calculate_total_price(items, discount):
    total = 0
    for i in range(len(items)):  # inefficient loop
        total = total + items[i]

    if discount > 0:
        if discount < 50:
            total = total - (total * discount / 100)
        else:
            total = total - (total * 0.5)  # magic number
    return total


def process_user_data(data):
    result = []
    for item in data:
        if item is not None:
            if isinstance(item, int):
                if item > 0:
                    result.append(item * 2)
                else:
                    result.append(item)
            else:
                result.append(0)
        else:
            result.append(-1)
    return result


class UserManager:
    def __init__(self, users):
        self.users = users

    def print_users(self):
        for i in range(len(self.users)):  # inefficient pattern
            print("User:", self.users[i])

    def find_user(self, name):
        for user in self.users:
            if user == name:
                return True
        return False


def insecure_login(username, password):
    if username == "admin" and password == "admin123":  # hardcoded credentials
        return True
    return False

