public class BankaHesabi {
    private double bakiye;

    public void paraYatir(double miktar) {
        if (miktar <= 0) throw new IllegalArgumentException("Miktar pozitif olmali");
        bakiye += miktar;
    }

    public boolean paraCek(double miktar) {
        if (miktar <= 0 || miktar > bakiye) return false;
        bakiye -= miktar;
        return true;
    }

    public double getBakiye() { return bakiye; }
}
