// CNC Shield v3 - Seri Port Menulu Kontrol (4 Eksen: X, Y, Z, A bagimsiz)
// EN: D8 | X: STEP D2, DIR D5 | Y: STEP D3, DIR D6 | Z: STEP D4, DIR D7 | A: STEP D12, DIR D13

const int EN_PIN = 8;
const int EKSEN_SAYISI = 4;

struct Eksen {
  const char* ad;
  int stepPin;
  int dirPin;
  unsigned int yarimPerUs;
};

Eksen eksenler[EKSEN_SAYISI] = {
  {"X", 2, 5, 1100},
  {"Y", 3, 6, 1100},
  {"Z", 4, 7, 550},
  {"A", 12, 13, 800}
};

void menuYazdir() {
  Serial.println();
  Serial.println("=== SCARA KONTROL MENUSU ===");
  Serial.println("Komutlar:");
  Serial.println("  H <X|Y|Z|A> <us>        -> Hiz ayarla (orn: H A 600)");
  Serial.println("  S <X|Y|Z|A> <+|-> <sn>   -> Tek eksen calistir (orn: S A + 4)");
  Serial.println("  T <+|-> <sn>             -> Tum eksenler ayni anda (orn: T - 3)");
  Serial.println("  D                        -> Mevcut hizlari goster");
  Serial.println("=============================");
  Serial.print("Hazir. ");
  for (int i = 0; i < EKSEN_SAYISI; i++) {
    Serial.print(eksenler[i].ad);
    Serial.print("=");
    Serial.print(eksenler[i].yarimPerUs);
    Serial.print("us ");
  }
  Serial.println();
}

int eksenIndex(char c) {
  c = toupper(c);
  if (c == 'X') return 0;
  if (c == 'Y') return 1;
  if (c == 'Z') return 2;
  if (c == 'A') return 3;
  return -1;
}

void eksenCalistirSure(int idx, bool yonIleri, float saniye) {
  if (idx < 0 || idx >= EKSEN_SAYISI || saniye <= 0) return;

  Eksen &e = eksenler[idx];
  digitalWrite(e.dirPin, yonIleri ? HIGH : LOW);

  unsigned long sureUs = (unsigned long)(saniye * 1000000.0f);
  unsigned long baslangic = micros();
  unsigned long sonAdim = micros();
  bool pinDurumu = false;

  Serial.print(e.ad);
  Serial.print(" calisiyor (");
  Serial.print(yonIleri ? "+" : "-");
  Serial.print(", ");
  Serial.print(saniye, 2);
  Serial.print(" sn, ");
  Serial.print(e.yarimPerUs);
  Serial.println(" us)...");

  while (micros() - baslangic < sureUs) {
    unsigned long simdi = micros();
    if (simdi - sonAdim >= e.yarimPerUs) {
      sonAdim = simdi;
      pinDurumu = !pinDurumu;
      digitalWrite(e.stepPin, pinDurumu ? HIGH : LOW);
    }
  }

  digitalWrite(e.stepPin, LOW);
  Serial.print(e.ad);
  Serial.println(" durdu.");
}

void tumunuCalistirSure(bool yonIleri, float saniye) {
  if (saniye <= 0) return;

  for (int i = 0; i < EKSEN_SAYISI; i++) {
    digitalWrite(eksenler[i].dirPin, yonIleri ? HIGH : LOW);
  }

  unsigned long sureUs = (unsigned long)(saniye * 1000000.0f);
  unsigned long baslangic = micros();
  unsigned long sonAdim[EKSEN_SAYISI];
  bool pinDurumu[EKSEN_SAYISI];

  unsigned long simdiIlk = micros();
  for (int i = 0; i < EKSEN_SAYISI; i++) {
    sonAdim[i] = simdiIlk;
    pinDurumu[i] = false;
  }

  Serial.print("TUM EKSENLER calisiyor (");
  Serial.print(yonIleri ? "+" : "-");
  Serial.print(", ");
  Serial.print(saniye, 2);
  Serial.println(" sn)...");

  while (micros() - baslangic < sureUs) {
    unsigned long simdi = micros();
    for (int i = 0; i < EKSEN_SAYISI; i++) {
      if (simdi - sonAdim[i] >= eksenler[i].yarimPerUs) {
        sonAdim[i] = simdi;
        pinDurumu[i] = !pinDurumu[i];
        digitalWrite(eksenler[i].stepPin, pinDurumu[i] ? HIGH : LOW);
      }
    }
  }

  for (int i = 0; i < EKSEN_SAYISI; i++) {
    digitalWrite(eksenler[i].stepPin, LOW);
  }
  Serial.println("Tum eksenler durdu.");
}

void komutIsle(String satir) {
  satir.trim();
  if (satir.length() == 0) return;

  char tip = toupper(satir.charAt(0));

  if (tip == 'D') {
    menuYazdir();
    return;
  }

  if (tip == 'H') {
    int ilkBos = satir.indexOf(' ');
    int ikinciBos = satir.indexOf(' ', ilkBos + 1);
    if (ilkBos < 0 || ikinciBos < 0) {
      Serial.println("Hatali format. Ornek: H A 600");
      return;
    }
    int idx = eksenIndex(satir.charAt(ilkBos + 1));
    unsigned int hiz = satir.substring(ikinciBos + 1).toInt();
    if (idx < 0 || hiz < 150 || hiz > 10000) {
      Serial.println("Eksen X/Y/Z/A ve hiz 150-10000 us olmali.");
      return;
    }
    eksenler[idx].yarimPerUs = hiz;
    Serial.print(eksenler[idx].ad);
    Serial.print(" yeni hizi: ");
    Serial.print(hiz);
    Serial.println(" us");
    return;
  }

  if (tip == 'S') {
    int b1 = satir.indexOf(' ');
    int b2 = satir.indexOf(' ', b1 + 1);
    int b3 = satir.indexOf(' ', b2 + 1);
    if (b1 < 0 || b2 < 0 || b3 < 0) {
      Serial.println("Hatali format. Ornek: S A + 4");
      return;
    }
    int idx = eksenIndex(satir.charAt(b1 + 1));
    char yon = satir.charAt(b2 + 1);
    float sn = satir.substring(b3 + 1).toFloat();
    if (idx < 0 || (yon != '+' && yon != '-') || sn <= 0) {
      Serial.println("Hatali parametre. Ornek: S A + 4");
      return;
    }
    eksenCalistirSure(idx, yon == '+', sn);
    return;
  }

  if (tip == 'T') {
    int b1 = satir.indexOf(' ');
    int b2 = satir.indexOf(' ', b1 + 1);
    if (b1 < 0 || b2 < 0) {
      Serial.println("Hatali format. Ornek: T + 3");
      return;
    }
    char yon = satir.charAt(b1 + 1);
    float sn = satir.substring(b2 + 1).toFloat();
    if ((yon != '+' && yon != '-') || sn <= 0) {
      Serial.println("Hatali parametre. Ornek: T + 3");
      return;
    }
    tumunuCalistirSure(yon == '+', sn);
    return;
  }

  Serial.println("Bilinmeyen komut. Menuyu gormek icin D yaz.");
}

void setup() {
  Serial.begin(115200);
  pinMode(EN_PIN, OUTPUT);
  digitalWrite(EN_PIN, LOW);

  for (int i = 0; i < EKSEN_SAYISI; i++) {
    pinMode(eksenler[i].stepPin, OUTPUT);
    pinMode(eksenler[i].dirPin, OUTPUT);
    digitalWrite(eksenler[i].stepPin, LOW);
    digitalWrite(eksenler[i].dirPin, LOW);
  }

  menuYazdir();
}

void loop() {
  if (Serial.available()) {
    String satir = Serial.readStringUntil('\n');
    komutIsle(satir);
  }
}