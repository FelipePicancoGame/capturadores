package com.getcapacitor;

// PARTES (Felipe 25/dez: o Android também "tem que ser menor"): o app sai só com o começo do jogo;
// o que faltar vem do site do jogo e fica guardado no celular. Mesma ideia do app-ios/partes/Partes.swift.
// Este arquivo é copiado para dentro do Capacitor pelo aplica.py.
import android.content.Context;
import android.net.ConnectivityManager;
import android.net.Uri;
import android.util.Log;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.Semaphore;
import org.json.JSONArray;
import org.json.JSONObject;

final class CVPartes {

    private static CVPartes unico;
    private final Context ctx;
    private final File pasta;
    private final Map<String, Integer> tamanhos = new HashMap<>();
    private String[] bases = new String[0];
    private final ConcurrentHashMap<String, Object> travas = new ConcurrentHashMap<>();
    private final Semaphore vagas = new Semaphore(6, true);

    static synchronized CVPartes de(Context c) {
        if (unico == null) unico = new CVPartes(c.getApplicationContext());
        return unico;
    }

    private CVPartes(Context c) {
        ctx = c;
        pasta = new File(c.getNoBackupFilesDir(), "partes");
        pasta.mkdirs();
        try (InputStream i = c.getAssets().open("public/partes.json")) {
            JSONObject j = new JSONObject(new String(tudo(i), "UTF-8"));
            JSONArray b = j.getJSONArray("bases");
            bases = new String[b.length()];
            for (int k = 0; k < bases.length; k++) bases[k] = b.getString(k);
            JSONArray a = j.getJSONArray("arquivos");
            for (int k = 0; k < a.length(); k++) tamanhos.put("/" + a.getJSONArray(k).getString(0), a.getJSONArray(k).getInt(1));
        } catch (Exception e) {
            Log.i("CVPARTES", "sem lista: " + e);
        }
        Log.i("CVPARTES", "lista " + tamanhos.size() + " arquivos");
    }

    private static byte[] tudo(InputStream i) throws IOException {
        ByteArrayOutputStream o = new ByteArrayOutputStream();
        byte[] b = new byte[65536];
        int n;
        while ((n = i.read(b)) > 0) o.write(b, 0, n);
        return o.toByteArray();
    }

    private File local(String p) {
        return new File(pasta, p.substring(1).replace("/", "~"));
    }

    private boolean tem(String p) {
        Integer n = tamanhos.get(p);
        return n != null && local(p).length() == n;
    }

    private boolean semLimite() {
        try {
            ConnectivityManager m = (ConnectivityManager) ctx.getSystemService(Context.CONNECTIVITY_SERVICE);
            boolean rede = m.getActiveNetwork() != null, paga = m.isActiveNetworkMetered();
            if (!rede || paga) aviso("não adianta agora: rede " + rede + " paga " + paga);
            return rede && !paga;
        } catch (Exception e) {
            aviso("rede: " + e);
            return false;
        }
    }

    /** Baixa e guarda. Pedidos iguais esperam o mesmo download. Nunca chamar na thread principal. */
    private boolean baixa(String p) {
        Object t = travas.computeIfAbsent(p, k -> new Object());
        synchronized (t) {
            if (tem(p)) return true;
            boolean vaga = false;
            try {
                vagas.acquire();
                vaga = true;
                int n = tamanhos.get(p);
                for (String base : bases) {
                    if (umaBase(base, p, n)) return true;
                }
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            } finally {
                if (vaga) vagas.release();
            }
            return false;
        }
    }

    private boolean umaBase(String base, String p, int n) {
        HttpURLConnection c = null;
        try {
            c = (HttpURLConnection) new URL(base + Uri.encode(p, "/")).openConnection();
            c.setConnectTimeout(15000);
            c.setReadTimeout(25000);
            int cod = c.getResponseCode();
            if (cod != 200) {
                aviso(base + p + " codigo " + cod);
                return false;
            }
            byte[] d;
            try (InputStream i = c.getInputStream()) {
                d = tudo(i);
            }
            if (d.length != n) {
                aviso(base + p + " tamanho " + d.length + " esperado " + n);
                return false;
            }
            File f = local(p), tmp = File.createTempFile("cvp", ".tmp", pasta);
            try (FileOutputStream o = new FileOutputStream(tmp)) {
                o.write(d);
            }
            if (tmp.renameTo(f)) return true;
            tmp.delete();
            return false;
        } catch (Exception e) {
            aviso(base + p + " " + e);
            return false;
        } finally {
            if (c != null) c.disconnect();
        }
    }

    private static int avisos;

    private static void aviso(String t) {
        if (avisos++ < 40) Log.i("CVPARTES", t);
    }

    private static String tipo(String p) {
        String e = p.substring(p.lastIndexOf('.') + 1).toLowerCase();
        switch (e) {
            case "webp": return "image/webp";
            case "png": return "image/png";
            case "jpg": case "jpeg": return "image/jpeg";
            case "gif": return "image/gif";
            case "svg": return "image/svg+xml";
            case "mp3": return "audio/mpeg";
            case "ogg": return "audio/ogg";
            case "wav": return "audio/wav";
            case "mp4": return "video/mp4";
            case "webm": return "video/webm";
            default: return "application/octet-stream";
        }
    }

    /** Resposta para o pedido, ou null se o arquivo está dentro do app (o Capacitor cuida). */
    static WebResourceResponse atende(Context c, WebResourceRequest r, Map<String, String> cab) {
        Uri u = r.getUrl();
        String p = u.getPath(), q = u.getQuery();
        if (p == null) return null;
        CVPartes s = de(c);
        Integer n = s.tamanhos.get(p);
        if (q != null && q.contains("pre=1")) {
            cab.put("Cache-Control", "no-store");
            // o corpo diz se deu certo: 1 = guardado, 0 = não deu (o código da resposta sai antes do download)
            return new WebResourceResponse("text/plain", "UTF-8", 200, "OK", cab, new Fluxo(s, p, 1, true));
        }
        if (n == null) return null;
        String faixa = r.getRequestHeaders().get("Range");
        if (faixa == null) faixa = r.getRequestHeaders().get("range");
        int codigo = 200;
        String motivo = "OK";
        if (faixa != null) {
            // o WebView pula sozinho até o ponto pedido (igual ao que o Capacitor faz)
            int de = 0, ate = n - 1;
            try {
                String[] x = faixa.split("=")[1].split("-");
                de = Integer.parseInt(x[0].trim());
                if (x.length > 1) ate = Math.min(ate, Integer.parseInt(x[1].trim()));
            } catch (Exception e) {
                de = 0;
            }
            codigo = 206;
            motivo = "Partial Content";
            cab.put("Accept-Ranges", "bytes");
            cab.put("Content-Range", "bytes " + de + "-" + ate + "/" + n);
        }
        return new WebResourceResponse(tipo(p), null, codigo, motivo, cab, new Fluxo(s, p, n, false));
    }

    /** Só baixa quando o WebView começa a ler (fora da thread que recebe os pedidos, para não travar os outros). */
    private static final class Fluxo extends InputStream {

        private final CVPartes s;
        private final String p;
        private final int n;
        private final boolean antes;
        private InputStream d;
        private volatile boolean fechado;

        Fluxo(CVPartes s, String p, int n, boolean antes) {
            this.s = s;
            this.p = p;
            this.n = n;
            this.antes = antes;
        }

        private synchronized InputStream abre() throws IOException {
            if (d != null) return d;
            if (antes) {
                boolean ok = !s.tamanhos.containsKey(p) || s.tem(p) || (s.semLimite() && s.baixa(p));
                return d = new ByteArrayInputStream(new byte[] { (byte) (ok ? '1' : '0') });
            }
            // sem internet: imagem espera até 10 min tentando de novo; som desiste em 5 s (a fala já passou)
            int vezes = p.endsWith(".mp3") ? 2 : 120;
            for (int k = 0; k < vezes && !fechado; k++) {
                if (s.tem(p) || s.baixa(p)) return d = new FileInputStream(s.local(p));
                try {
                    Thread.sleep(5000);
                } catch (InterruptedException e) {
                    break;
                }
            }
            throw new IOException("parte não veio: " + p);
        }

        @Override
        public int available() throws IOException {
            InputStream x = d;
            return x == null ? n : x.available();
        }

        @Override
        public int read() throws IOException {
            return abre().read();
        }

        @Override
        public int read(byte[] b, int o, int l) throws IOException {
            return abre().read(b, o, l);
        }

        @Override
        public long skip(long k) throws IOException {
            return k <= 0 ? 0 : abre().skip(k);
        }

        @Override
        public void close() throws IOException {
            fechado = true;
            InputStream x = d;
            if (x != null) x.close();
        }
    }
}
