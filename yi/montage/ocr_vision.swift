// Texte d'une image (Apple Vision, VNRecognizeTextRequest, précision maximale, français et anglais), pour le surlignage
// des captures du montage long (yi/montage/surligne.py). Écrit sur la sortie standard un JSON :
// {"largeur": L, "hauteur": H, "lignes": [{"texte": "...", "boite": [x0, y0, x1, y1],
//                                          "mots": [{"texte": "...", "boite": [x0, y0, x1, y1]}]}]}
// Boîtes en repère image normalisé, origine en haut à gauche.
// Usage : swiftc -O ocr_vision.swift -o ocr_vision && ./ocr_vision <image>
import Foundation
import Vision
import AppKit

func boite(_ b: CGRect) -> [Double] {
    return [Double(b.minX), Double(1 - b.maxY), Double(b.maxX), Double(1 - b.minY)]
}

let url = URL(fileURLWithPath: CommandLine.arguments[1])
guard let image = NSImage(contentsOf: url),
      let cg = image.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
    FileHandle.standardError.write("image illisible : \(url.path)\n".data(using: .utf8)!)
    exit(2)
}
let requete = VNRecognizeTextRequest()
requete.recognitionLevel = .accurate
requete.recognitionLanguages = ["fr-FR", "en-US"]
requete.usesLanguageCorrection = true
try VNImageRequestHandler(cgImage: cg, options: [:]).perform([requete])
var lignes: [[String: Any]] = []
for obs in requete.results ?? [] {
    guard let candidat = obs.topCandidates(1).first else { continue }
    let texte = candidat.string
    var mots: [[String: Any]] = []
    texte.enumerateSubstrings(in: texte.startIndex..<texte.endIndex, options: .byWords) { mot, plage, _, _ in
        guard let mot = mot, let b = try? candidat.boundingBox(for: plage) else { return }
        mots.append(["texte": mot, "boite": boite(b.boundingBox)])
    }
    lignes.append(["texte": texte, "boite": boite(obs.boundingBox), "mots": mots])
}
let sortie: [String: Any] = ["largeur": cg.width, "hauteur": cg.height, "lignes": lignes]
let donnees = try JSONSerialization.data(withJSONObject: sortie)
print(String(data: donnees, encoding: .utf8)!)
