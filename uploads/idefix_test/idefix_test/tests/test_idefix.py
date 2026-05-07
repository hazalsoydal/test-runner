from pages.home_page import HomePage
from pages.results_page import ResultsPage
from pages.basket_page import BasketPage
import time


def test_add_book_and_checkout(driver):
    # 1. Go to idefix and search
    home = HomePage(driver)
    home.go_to()
    home.search("kitap")

    # 2. Add first result to basket
    results = ResultsPage(driver)
    results.add_first_item_to_basket()

    # 3. Go to basket, increase qty, checkout
    basket = BasketPage(driver)
    basket.go_to_basket()
    basket.increase_quantity()
    time.sleep(5)  # bi urun daha eklendi mi bakmak icin
    basket.checkout()