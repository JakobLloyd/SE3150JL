import os
import tempfile

from wishlist import WishList

# a throwaway file, so this does not touch your wishlist.pkl
path = os.path.join(tempfile.mkdtemp(), "demo.pkl")
wishes = WishList(path)

wishes.add_item("socks")
wishes.add_item("bike")
print("items:", wishes.load_items())
print("removed bike:", wishes.remove_item("bike"))
print("removed bike again:", wishes.remove_item("bike"))
print("items:", wishes.load_items())
