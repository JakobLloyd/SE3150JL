import os.path
import pickle

class WishList:
    def __init__(self, filename="wishlist.pkl"):
        self.fname = filename
        if not os.path.isfile(self.fname):
            self.save_items([])

    def load_items(self):
        with open(self.fname, 'rb') as f:
            items = pickle.load(f)
        return items

    def save_items(self, items):
        with open(self.fname, 'wb') as f:
            pickle.dump(items, f)

    def add_item(self, item):
        items = self.load_items()
        items.append(item)
        self.save_items(items)

    def remove_item(self, item):
        items = self.load_items()
        if item not in items:
            return False
        items.remove(item)
        self.save_items(items)
        return True
