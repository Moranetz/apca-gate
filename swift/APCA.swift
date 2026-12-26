import Foundation

/// APCA-W3 0.1.9 lightness contrast (Lc), the same maths as apca.py.
/// Positive is dark text on a light ground, negative is light text on dark.
public enum APCA {

    public static func lc(text: UInt32, background: UInt32) -> Double {
        let yText = luminance(text), yGround = luminance(background)
        guard abs(yGround - yText) >= 0.0005 else { return 0 }
        if yGround > yText {
            let s = (pow(yGround, 0.56) - pow(yText, 0.57)) * 1.14
            return s < 0.1 ? 0 : (s - 0.027) * 100
        }
        let s = (pow(yGround, 0.65) - pow(yText, 0.62)) * 1.14
        return s > -0.1 ? 0 : (s + 0.027) * 100
    }

    /// `rgb` is 0xRRGGBB. The channel exponent is 2.4 by design; it is not the sRGB curve.
    private static func luminance(_ rgb: UInt32) -> Double {
        func channel(_ shift: UInt32) -> Double { pow(Double((rgb >> shift) & 0xff) / 255, 2.4) }
        let y = 0.2126729 * channel(16) + 0.7151522 * channel(8) + 0.0721750 * channel(0)
        return y > 0.022 ? y : y + pow(0.022 - y, 1.414)
    }
}
