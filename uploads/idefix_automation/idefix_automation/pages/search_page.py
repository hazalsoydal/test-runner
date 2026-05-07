from appium.webdriver.common.appiumby import AppiumBy
from pages.base_page import BasePage
import time


class SearchPage(BasePage):

    SEPETE_EKLE  = (AppiumBy.XPATH, '(//android.widget.Button[@content-desc="Sepete Ekle"])[1]')
    SEPETE_GIT   = (AppiumBy.XPATH, '//android.widget.Button[@content-desc="Sepete Git"]')
    SEPETI_ONAYLA = (AppiumBy.XPATH, '//android.widget.Button[@content-desc="Sepeti Onayla"]')

    
    KREDI_KARTI_SEC = (AppiumBy.ACCESSIBILITY_ID, 'Kredi Kartı / Banka Kartı ile Öde')


    KART_NUMARASI   = (AppiumBy.XPATH, '//android.view.View[@content-desc="Ödeme Yöntemi"]/android.view.View/android.view.View/android.view.View/android.view.View[2]/android.widget.EditText[1]')


    KART_ISIM       = (AppiumBy.XPATH, '//android.view.View[@content-desc="Ödeme Yöntemi"]/android.view.View/android.view.View/android.view.View/android.view.View[2]/android.widget.EditText[2]')


    SON_KULLANMA    = (AppiumBy.XPATH, '//android.view.View[@content-desc="Ödeme Yöntemi"]/android.view.View/android.view.View/android.view.View/android.view.View[2]/android.widget.EditText[3]')


    GUVENLIK_KODU   = (AppiumBy.XPATH, '//android.view.View[@content-desc="Ödeme Yöntemi"]/android.view.View/android.view.View/android.view.View/android.view.View[2]/android.widget.EditText[4]')


    ONAY_CHECKBOX   = (AppiumBy.XPATH, '//android.widget.CheckBox')


    ONAYLA_VE_BITIR = (AppiumBy.XPATH, '//android.widget.Button[@content-desc="Onayla ve Bitir"]')

    def search(self, keyword):
        print(f"aranıyor: {keyword}")
        # 2 kez tıkla
        self.driver.tap([(485, 209)])
        time.sleep(2)
        self.driver.tap([(485, 209)])
        time.sleep(1)
        # Eğer input alanı varsa ve içinde yazı varsa temizle
        search_input = (AppiumBy.XPATH, '//android.widget.EditText')
        if self.is_element_present(*search_input, timeout=3):
            element = self.wait_for_element(*search_input)
            if element.text and element.text != "":
                print("mevcut yazı tanımlanıyor")
                element.clear()

        # aramayı yaz
        self.driver.execute_script("mobile: type", {"text": keyword})
        time.sleep(1)
        self.driver.press_keycode(66)  # Enter
        time.sleep(3)  # Arama sonuçları yüklensin
        print("arama tamamlandı")
   
    def add_first_product_to_cart(self):
        print("ilk urunu ekliyorum")
        self.click(*self.SEPETE_EKLE)

    def go_to_cart(self):
        print("sepete gidiyorum")
        time.sleep(2)  #bekle popup acılsın
        self.click(*self.SEPETE_GIT)

    def sepeti_onayla(self):
        print("sepet onyalanıyor")
        time.sleep(2)  # Sepet sayfası yüklensin
        self.driver.tap([(847, 2046)])

    def kart_bilgilerini_gir(self, kart_no, isim, skt, cvv):
        print("ödeme sayfasına gidiliyor")

        # Kredi Kartı şle öde
        print("Kredi Kartı / Banka Kartı ile Öde seçiliyor...")
        self.click(*self.KREDI_KARTI_SEC)
        time.sleep(1)  

        # Kart numarasını yaz
        print(f"kart numarası giriliyor: {kart_no}")
        self.type_text(*self.KART_NUMARASI, kart_no)
        time.sleep(0.5)

        # Kart üzerindeki ismi yaz
        print(f"kart ismi giriliyor: {isim}")
        self.type_text(*self.KART_ISIM, isim)
        time.sleep(0.5)

        # Son kullanma tarihini yaz 
        print(f"son kullanma tarihi giriliyor: {skt}")
        self.type_text(*self.SON_KULLANMA, skt)
        time.sleep(0.5)

        # Güvenlik kodunu yaz
        print(f"güvenlik kodu giriliyor: {cvv}")
        self.type_text(*self.GUVENLIK_KODU, cvv)
        time.sleep(0.5)

        # Klavyeyi kapat
        self.driver.press_keycode(66)
        time.sleep(1)

        # ccheckbox icin issaretle
        # wait_for_element_clickable ile checkbox görünene kadar bekle
        print("ön bilgilendirme formu onaylanıyor...")
        self.wait_for_element_clickable(AppiumBy.XPATH, '//android.widget.CheckBox')
        self.click(*self.ONAY_CHECKBOX)
        time.sleep(0.5)

        # Onayla ve Bitir butonuna tıkla
        print(" 'Onayla ve Bitir' butonuna tıklanıyor...")
        self.click(*self.ONAYLA_VE_BITIR)
        time.sleep(2)  # Sonuç ekranı yüklensin
        print("çdeme tamamlandı!")
