// Checks APCA.swift against the committed apca-w3 values.
// swiftc swift/APCA.swift swift/main.swift -o apca-swift && ./apca-swift tests/reference_apca_w3_0.1.9.json
import Foundation

guard CommandLine.arguments.count == 2,
      let data = FileManager.default.contents(atPath: CommandLine.arguments[1]),
      let json = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
      let pairs = json["pairs"] as? [[Any]], !pairs.isEmpty else {
    print("usage: apca-swift tests/reference_apca_w3_0.1.9.json")
    exit(2)
}

func rgb(_ value: Any) -> UInt32? { (value as? String).flatMap { UInt32($0.dropFirst(), radix: 16) } }

var bad = 0
for pair in pairs {
    guard pair.count == 3, let text = rgb(pair[0]), let ground = rgb(pair[1]),
          let expected = (pair[2] as? NSNumber)?.doubleValue else { bad += 1; continue }
    let got = APCA.lc(text: text, background: ground)
    if abs(got - expected) > 1e-9 {
        bad += 1
        print("\(pair[0]) on \(pair[1]): got \(got), expected \(expected)")
    }
}
print("\(pairs.count - bad) of \(pairs.count) match")
exit(bad == 0 ? 0 : 1)
