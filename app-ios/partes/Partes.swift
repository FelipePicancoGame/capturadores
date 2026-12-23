// PARTES22DEZ (Felipe: "baixar o começo e depois, conforme vai jogando, baixar o resto"):
// o app sai so com o comeco do jogo; o que faltar vem do site do jogo e fica guardado no celular.
// Este trecho e colado no fim do WebViewAssetHandler.swift do Capacitor pelo aplica.py.
final class CVPartes: NSObject {
    static let shared = CVPartes()
    private var tamanhos: [String: Int] = [:]
    private var bases: [String] = []
    private var fila: [String: [(Bool) -> Void]] = [:]
    private let pasta: URL
    private let qualquer: URLSession
    private let soWifi: URLSession

    override init() {
        var dir = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0].appendingPathComponent("partes", isDirectory: true)
        try? FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
        var rv = URLResourceValues()
        rv.isExcludedFromBackup = true
        try? dir.setResourceValues(rv)
        pasta = dir
        let a = URLSessionConfiguration.default
        a.timeoutIntervalForRequest = 25
        a.httpMaximumConnectionsPerHost = 6
        a.urlCache = nil
        qualquer = URLSession(configuration: a)
        let b = URLSessionConfiguration.default
        b.timeoutIntervalForRequest = 25
        b.allowsExpensiveNetworkAccess = false
        b.allowsConstrainedNetworkAccess = false
        b.urlCache = nil
        soWifi = URLSession(configuration: b)
        super.init()
        if let u = Bundle.main.url(forResource: "partes", withExtension: "json", subdirectory: "public"),
           let d = try? Data(contentsOf: u),
           let j = (try? JSONSerialization.jsonObject(with: d)) as? [String: Any] {
            bases = j["bases"] as? [String] ?? []
            for f in j["arquivos"] as? [[Any]] ?? [] {
                if f.count > 1, let p = f[0] as? String, let n = f[1] as? NSNumber { tamanhos["/" + p] = n.intValue }
            }
        }
        NSLog("PARTES lista %d arquivos", tamanhos.count)
    }

    /// O arquivo faz parte do que ficou fora do app?
    func deFora(_ caminho: String) -> Bool { return tamanhos[caminho] != nil }

    func local(_ caminho: String) -> URL {
        return pasta.appendingPathComponent(String(caminho.dropFirst()).replacingOccurrences(of: "/", with: "~"))
    }

    func tem(_ caminho: String) -> Bool {
        guard let n = tamanhos[caminho],
              let v = try? FileManager.default.attributesOfItem(atPath: local(caminho).path)[.size] as? NSNumber else { return false }
        return v.intValue == n
    }

    /// Chamar sempre na thread principal. Pedidos iguais dividem o mesmo download.
    func baixa(_ caminho: String, wifi: Bool, pronto: @escaping (Bool) -> Void) {
        if tem(caminho) { pronto(true); return }
        let chave = (wifi ? "w" : "q") + caminho
        if fila[chave] != nil { fila[chave]?.append(pronto); return }
        fila[chave] = [pronto]
        tenta(caminho, 0, wifi) { ok in
            let espera = self.fila.removeValue(forKey: chave) ?? []
            espera.forEach { $0(ok) }
        }
    }

    private func tenta(_ caminho: String, _ i: Int, _ wifi: Bool, _ fim: @escaping (Bool) -> Void) {
        guard i < bases.count, let n = tamanhos[caminho],
              let esc = caminho.addingPercentEncoding(withAllowedCharacters: .urlPathAllowed),
              let url = URL(string: bases[i] + esc) else { fim(false); return }
        let destino = local(caminho)
        (wifi ? soWifi : qualquer).dataTask(with: url) { data, resp, _ in
            var ok = false
            if (resp as? HTTPURLResponse)?.statusCode == 200, let d = data, d.count == n {
                ok = (try? d.write(to: destino, options: .atomic)) != nil
            }
            DispatchQueue.main.async {
                if ok { fim(true) } else { self.tenta(caminho, i + 1, wifi, fim) }
            }
        }.resume()
    }
}

extension WebViewAssetHandler {
    /// Devolve true se este pedido ficou por conta do CVPartes.
    func partesAtende(_ webView: WKWebView, _ task: WKURLSchemeTask) -> Bool {
        guard let url = task.request.url else { return false }
        let p = CVPartes.shared, caminho = url.path
        let antecipado = url.query?.contains("pre=1") == true
        guard p.deFora(caminho) else {
            if antecipado { partesResponde(task, url, 200); return true }
            return false
        }
        if antecipado {
            p.baixa(caminho, wifi: true) { ok in self.partesResponde(task, url, ok ? 200 : 503) }
            return true
        }
        if p.tem(caminho) { return false }
        partesInsiste(webView, task, caminho, 0)
        return true
    }

    /// Sem internet: imagem espera ate 10 min tentando de novo; som desiste em 10 s (a fala ja passou).
    private func partesInsiste(_ webView: WKWebView, _ task: WKURLSchemeTask, _ caminho: String, _ n: Int) {
        if task.stopped { return }
        CVPartes.shared.baixa(caminho, wifi: false) { ok in
            if task.stopped { return }
            if ok { self.webView(webView, start: task); return }
            if n >= (caminho.hasSuffix(".mp3") ? 1 : 120) { task.didFailWithError(URLError(.notConnectedToInternet)); return }
            DispatchQueue.main.asyncAfter(deadline: .now() + 5) { self.partesInsiste(webView, task, caminho, n + 1) }
        }
    }

    private func partesResponde(_ task: WKURLSchemeTask, _ url: URL, _ codigo: Int) {
        if task.stopped { return }
        guard let r = HTTPURLResponse(url: url, statusCode: codigo, httpVersion: nil, headerFields: ["Content-Type": "text/plain", "Cache-Control": "no-store"]) else { return }
        task.didReceive(r)
        task.didReceive(Data())
        task.didFinish()
    }
}
