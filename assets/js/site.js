/* ZEC IR — site runtime: nav, live data, charts. */
(() => {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const ZAT = 1e8;

  /* ---------- formatting ---------- */
  const LOC = { es: "es-ES", pt: "pt-BR", tr: "tr-TR", zh: "zh-CN", ja: "ja-JP", ko: "ko-KR", ru: "ru-RU", de: "de-DE", fr: "fr-FR", sk: "sk-SK", cs: "cs-CZ" }[document.documentElement.lang.slice(0, 2)] || "en-US";
  const dec = (t) => (/^(en|zh|ja|ko)/.test(LOC) ? t : t.replace(".", ",")); // CJK locales use a decimal point
  const pc = (n) => (/^tr/.test(LOC) ? "%" + n : /^(es|fr|de|ru|sk|cs)/.test(LOC) ? n + "\u00a0%" : n + "%"); // tr: %70,8; es/fr/de/ru/sk/cs: 70,8 %
  const fmt = {
    usd(v, d) {
      if (v == null || isNaN(v)) return "—";
      if (d == null) d = v >= 100 ? 0 : v >= 1 ? 2 : 4;
      return "$" + v.toLocaleString(LOC, { minimumFractionDigits: d, maximumFractionDigits: d });
    },
    compact(v, pre = "") {
      if (v == null || isNaN(v)) return "—";
      const a = Math.abs(v);
      if (a >= 1e12) return pre + dec((v / 1e12).toFixed(2).replace(/\.0+$/, "")) + "T";
      if (a >= 1e9) return pre + dec((v / 1e9).toFixed(2).replace(/\.0+$/, "")) + "B";
      if (a >= 1e6) return pre + dec((v / 1e6).toFixed(2).replace(/\.0+$/, "")) + "M";
      if (a >= 1e4) return pre + dec((v / 1e3).toFixed(1).replace(/\.0+$/, "")) + "K";
      return pre + Math.round(v).toLocaleString(LOC);
    },
    axis(v) {
      const a = Math.abs(v), t = (x) => (+x.toFixed(2)).toString();
      if (a >= 1e12) return t(v / 1e12) + "T"; if (a >= 1e9) return t(v / 1e9) + "B";
      if (a >= 1e6) return t(v / 1e6) + "M"; if (a >= 1e4) return t(v / 1e3) + "K";
      return v.toLocaleString(LOC);
    },
    int(v) { return v == null || isNaN(v) ? "—" : Math.round(v).toLocaleString(LOC); },
    pct(v, d = 1) { return v == null || isNaN(v) ? "—" : pc(dec(v.toFixed(d))); },
    signed(v, d = 1) { return v == null || isNaN(v) ? "" : (v >= 0 ? "+" : "−") + pc(dec(Math.abs(v).toFixed(d))); },
    zec(v, d = 0) { return v == null || isNaN(v) ? "—" : v.toLocaleString("en-US", { maximumFractionDigits: d, minimumFractionDigits: d }) + " ZEC"; },
    date(ts) { return new Date(ts).toLocaleDateString("en-GB", { year: "numeric", month: "short", day: "numeric", timeZone: "UTC" }); },
    month(ts) { return new Date(ts).toLocaleDateString("en-GB", { year: "numeric", month: "short", timeZone: "UTC" }); },
  };
  window.ZFMT = fmt;

  /* ---------- nav ---------- */
  const head = $(".site-head");
  if (head) {
    const onScroll = () => head.classList.toggle("scrolled", scrollY > 8);
    addEventListener("scroll", onScroll, { passive: true }); onScroll();
    const btn = $(".menu-btn"), nav = $("#nav");
    btn && btn.addEventListener("click", () => {
      const open = nav.classList.toggle("open");
      btn.setAttribute("aria-expanded", open);
      const cur = $(".nav-g.current"); if (open && cur) { cur.classList.add("open"); cur.querySelector(".nav-b").setAttribute("aria-expanded", "true"); }
    });
    const groups = $$(".nav-g");
    const closeAll = (except) => groups.forEach((g) => { if (g !== except) { g.classList.remove("open"); g.querySelector(".nav-b").setAttribute("aria-expanded", "false"); } });
    groups.forEach((g) => {
      const b = g.querySelector(".nav-b");
      if (g.querySelector("a[aria-current]")) g.classList.add("current");
      b.addEventListener("click", (e) => { e.stopPropagation(); const o = !g.classList.contains("open"); closeAll(g); g.classList.toggle("open", o); b.setAttribute("aria-expanded", o); });
    });
    document.addEventListener("click", (e) => { if (!e.target.closest(".nav-g")) closeAll(); });
    document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeAll(); });
  }

  /* ---------- long source lists: first 8 shown on phones; any citation or link to a hidden one opens the list ---------- */
  $$("ol.sources").forEach((ol, k) => {
    const n = ol.children.length; if (n <= 10) return;
    ol.classList.add("clip"); ol.id = ol.id || "srcList" + k;
    const b = Object.assign(document.createElement("button"), { type: "button", className: "src-more", textContent: `Show all ${n} sources` });
    b.setAttribute("aria-expanded", "false"); b.setAttribute("aria-controls", ol.id);
    b.onclick = () => { const open = ol.classList.toggle("clip"); b.setAttribute("aria-expanded", String(!open)); b.textContent = open ? `Show all ${n} sources` : "Show fewer"; };
    ol.after(b);
    const reveal = (id) => { const li = id && document.getElementById(id); if (li && ol.contains(li) && ol.classList.contains("clip")) { ol.classList.remove("clip"); b.setAttribute("aria-expanded", "true"); b.textContent = "Show fewer"; } };
    document.addEventListener("click", (e) => { const a = e.target.closest('a[href^="#src-"]'); if (a) reveal(a.getAttribute("href").slice(1)); }, true);
    window.addEventListener("hashchange", () => reveal(location.hash.slice(1)));
    const openQA = () => { const h = location.hash.slice(1); const el = h && document.getElementById(h); if (el && el.tagName === "DETAILS") { el.open = true; el.scrollIntoView({ block: "start" }); } };
    window.addEventListener("hashchange", openQA); openQA();
    document.querySelectorAll("details.qa[id] > .a").forEach((a) => {
      const id = a.parentElement.id, l = document.createElement("a");
      const QL = { es: ["Enlace a esta respuesta", "Enlace copiado"], pt: ["Link para esta resposta", "Link copiado"], tr: ["Bu yanıtın bağlantısı", "Bağlantı kopyalandı"], zh: ["链接到此回答", "链接已复制"], ja: ["この回答へのリンク", "リンクをコピーしました"], ko: ["이 답변 링크", "링크가 복사되었습니다"], ru: ["Ссылка на этот ответ", "Ссылка скопирована"], de: ["Link zu dieser Antwort", "Link kopiert"], fr: ["Lien vers cette réponse", "Lien copié"], sk: ["Odkaz na túto odpoveď", "Odkaz skopírovaný"], cs: ["Odkaz na tuto odpověď", "Odkaz zkopírován"] }[document.documentElement.lang.slice(0, 2)] || ["Link to this answer", "Link copied"];
      l.className = "qa-link"; l.href = "#" + id; l.textContent = QL[0];
      l.addEventListener("click", (e) => {
        const url = location.href.split("#")[0] + "#" + id;
        if (navigator.clipboard) { e.preventDefault(); history.replaceState(null, "", "#" + id); navigator.clipboard.writeText(url).then(() => { l.textContent = QL[1]; setTimeout(() => (l.textContent = QL[0]), 1500); }); }
      });
      a.appendChild(l);
    });
    if (location.hash.startsWith("#src-")) { reveal(location.hash.slice(1)); const li = document.getElementById(location.hash.slice(1)); li && li.scrollIntoView(); }
  });

  /* ---------- long lists: [data-more=N] shows the first N items; using the list's filter, or a ?page= link, shows all ---------- */
  $$("[data-more]").forEach((box) => {
    const n = +box.dataset.more, items = [...box.querySelectorAll(box.dataset.moreItem)];
    if (items.length <= n + 2) return;
    const more = Object.assign(document.createElement("button"), { type: "button", className: "src-more more-all" });
    const set = (open) => { items.forEach((x, i) => x.classList.toggle("cut", !open && i >= n)); more.hidden = open; };
    more.textContent = `Show all ${items.length} ${box.dataset.moreUnit || "items"}`;
    more.onclick = () => { set(true); items[n] && items[n].scrollIntoView({ block: "nearest" }); };
    (box.closest(".tbl-wrap") || box).after(more);
    const off = box.dataset.moreOff && document.querySelector(box.dataset.moreOff);
    if (off) ["change", "click"].forEach((ev) => off.addEventListener(ev, () => set(true)));
    set(new URLSearchParams(location.search).has("page") || (location.hash && box.querySelector(location.hash.replace(/[^#\w-]/g, ""))));
  });

  /* ---------- address checker (guide pages): prefix only, never leaves the browser ---------- */
  if ($("#addrIn")) {
    const T = {
      en: { go: "What to do", key: "<b>This looks like a private key or viewing key, not an address.</b> Never paste keys or seed phrases into any website. Clear this box.", seed: "<b>This looks like words, possibly a seed phrase.</b> Never type a seed phrase into any website. Clear this box.", tex: "<b>TEX address</b> (transparent-source-only, ZIP 320), usually an exchange deposit address. It accepts funds only from a transparent address.", t: "<b>Transparent address</b> (legacy t-address). Balances are public, and these addresses are not quantum-safe: NU8 added post-quantum transparent receivers that holders move to themselves.", zs: "<b>Sapling address.</b> Since NU8 the Sapling pool is closed to deposits, so do not send new funds here. Funds already in Sapling can still be moved out, and a proposal would pause Sapling withdrawals from 12 January 2027.", zc: "<b>Sprout address</b> (the 2016 shielded pool). Sprout became unspendable at NU7.", u: "<b>Unified address.</b> It bundles receivers for several pools, and an up-to-date wallet picks the best one. Where your existing funds sit depends on your wallet: check its balance screen for Sapling, Orchard or Ironwood amounts.", none: "Not a recognised Zcash mainnet address prefix. Check you copied the whole address." },
      es: { go: "Qué hacer", key: "<b>Esto parece una clave privada o de visualización, no una dirección.</b> Nunca pegues claves ni frases semilla en un sitio web. Borra este campo.", seed: "<b>Parecen palabras, quizá una frase semilla.</b> Nunca escribas una frase semilla en un sitio web. Borra este campo.", tex: "<b>Dirección TEX</b> (solo origen transparente, ZIP 320), normalmente de depósito en un exchange. Solo acepta fondos desde una dirección transparente.", t: "<b>Dirección transparente</b> (t-address antigua). Los saldos son públicos y no es resistente a la computación cuántica: NU8 añadió receptores transparentes poscuánticos a los que cada tenedor debe mover sus fondos.", zs: "<b>Dirección Sapling.</b> Desde NU8 el fondo Sapling no admite depósitos: no envíes fondos nuevos aquí. Los fondos que ya están en Sapling pueden sacarse, y una propuesta pausaría las retiradas de Sapling desde el 12 de enero de 2027.", zc: "<b>Dirección Sprout</b> (el fondo blindado de 2016). Sprout dejó de poder gastarse con NU7.", u: "<b>Dirección unificada.</b> Agrupa receptores de varios fondos y una cartera actualizada elige el mejor. Dónde están tus fondos actuales depende de tu cartera: revisa su pantalla de saldo (Sapling, Orchard o Ironwood).", none: "No es un prefijo de dirección de Zcash reconocido. Comprueba que copiaste la dirección completa." },
      pt: { go: "O que fazer", key: "<b>Isto parece uma chave privada ou de visualização, não um endereço.</b> Nunca cole chaves ou frases-semente em um site. Apague este campo.", seed: "<b>Parecem ser palavras, talvez uma frase-semente.</b> Nunca digite uma frase-semente em um site. Apague este campo.", tex: "<b>Endereço TEX</b> (somente origem transparente, ZIP 320), normalmente de depósito em exchange. Só aceita fundos vindos de um endereço transparente.", t: "<b>Endereço transparente</b> (t-address antigo). Os saldos são públicos e não é resistente à computação quântica: o NU8 adicionou receptores transparentes pós-quânticos para os quais cada detentor precisa mover seus fundos.", zs: "<b>Endereço Sapling.</b> Desde o NU8 o pool Sapling não aceita depósitos: não envie fundos novos para cá. Fundos que já estão no Sapling ainda podem sair, e uma proposta pausaria os saques do Sapling a partir de 12 de janeiro de 2027.", zc: "<b>Endereço Sprout</b> (o pool blindado de 2016). O Sprout ficou impossível de gastar no NU7.", u: "<b>Endereço unificado.</b> Reúne receptores de vários pools e uma carteira atualizada escolhe o melhor. Onde estão seus fundos atuais depende da carteira: confira a tela de saldo (Sapling, Orchard ou Ironwood).", none: "Prefixo de endereço Zcash não reconhecido. Confira se copiou o endereço inteiro." },
      tr: { go: "Ne yapmalı", key: "<b>Bu bir adres değil, özel anahtar veya görüntüleme anahtarı gibi görünüyor.</b> Anahtarları veya kurtarma ifadelerini asla bir web sitesine yapıştırmayın. Bu kutuyu temizleyin.", seed: "<b>Bu kelimeler, belki bir kurtarma ifadesi gibi görünüyor.</b> Kurtarma ifadenizi asla bir web sitesine yazmayın. Bu kutuyu temizleyin.", tex: "<b>TEX adresi</b> (yalnızca şeffaf kaynaklı, ZIP 320), genellikle bir borsa yatırma adresi. Yalnızca şeffaf bir adresten gelen fonları kabul eder.", t: "<b>Şeffaf adres</b> (eski t-adres). Bakiyeler herkese açıktır ve kuantum bilgisayarlara karşı güvenli değildir: NU8, sahiplerin fonlarını kendilerinin taşıyacağı kuantum sonrası şeffaf alıcılar ekledi.", zs: "<b>Sapling adresi.</b> NU8'den beri Sapling havuzu yatırmalara kapalı; buraya yeni fon göndermeyin. Sapling'deki fonlar hâlâ çıkarılabilir; bir öneri, Sapling çekimlerini 12 Ocak 2027'den itibaren durdurmayı öngörüyor.", zc: "<b>Sprout adresi</b> (2016'nın korumalı havuzu). Sprout NU7 ile harcanamaz hale geldi.", u: "<b>Birleşik adres.</b> Birkaç havuzun alıcılarını bir araya getirir ve güncel bir cüzdan en iyisini seçer. Mevcut fonlarınızın nerede olduğu cüzdanınıza bağlıdır: bakiye ekranında Sapling, Orchard veya Ironwood tutarlarına bakın.", none: "Tanınan bir Zcash ana ağ adres öneki değil. Adresin tamamını kopyaladığınızdan emin olun." },
      zh: { go: "该怎么做", key: "<b>这看起来是私钥或查看密钥，而不是地址。</b>切勿把密钥或助记词粘贴到任何网站。请清空此框。", seed: "<b>这看起来是一串单词，可能是助记词。</b>切勿在任何网站输入助记词。请清空此框。", tex: "<b>TEX 地址</b>（仅限透明来源，ZIP 320），通常是交易所的充值地址。它只接受来自透明地址的资金。", t: "<b>透明地址</b>（传统 t 地址）。余额公开，且这类地址不抗量子：NU8 新增了抗量子透明接收地址，需持有人自行迁移。", zs: "<b>Sapling 地址。</b>自 NU8 起 Sapling 池已关闭存入，请勿向此处发送新资金。已在 Sapling 中的资金仍可转出；一项提案将从 2027 年 1 月 12 日起暂停 Sapling 提取。", zc: "<b>Sprout 地址</b>（2016 年的屏蔽池）。Sprout 自 NU7 起已无法花费。", u: "<b>统一地址。</b>它打包了多个资金池的接收方，最新版钱包会自动选择最佳的一个。你现有资金所在的池取决于钱包：请在余额页面查看 Sapling、Orchard 或 Ironwood 的金额。", none: "不是可识别的 Zcash 主网地址前缀。请确认已复制完整地址。" },
      ja: { go: "どうすればよいか", key: "<b>これはアドレスではなく、秘密鍵またはビューイングキーのようです。</b>鍵やシードフレーズをウェブサイトに貼り付けないでください。この欄を消去してください。", seed: "<b>単語の並びで、シードフレーズの可能性があります。</b>シードフレーズをウェブサイトに入力しないでください。この欄を消去してください。", tex: "<b>TEX アドレス</b>（透明な送金元専用、ZIP 320）。通常は取引所の入金アドレスで、透明アドレスからの資金のみ受け付けます。", t: "<b>透明アドレス</b>（従来の t アドレス）。残高は公開されており、量子耐性もありません。NU8 で耐量子の透明受信先が追加され、保有者が自分で移します。", zs: "<b>Sapling アドレス。</b>NU8 以降 Sapling プールは入金を受け付けないため、新たな資金を送らないでください。すでに Sapling にある資金は引き続き移動できます。2027年1月12日から Sapling からの引き出しを一時停止する提案があります。", zc: "<b>Sprout アドレス</b>（2016年のシールドプール）。Sprout は NU7 で使用不能になりました。", u: "<b>ユニファイドアドレス。</b>複数のプールの受信先をまとめたもので、最新のウォレットが最適なものを選びます。既存の資金がどこにあるかはウォレット次第です。残高画面で Sapling、Orchard、Ironwood の金額を確認してください。", none: "Zcash メインネットのアドレス接頭辞として認識できません。アドレス全体をコピーしたか確認してください。" },
      ko: { go: "해야 할 일", key: "<b>주소가 아니라 개인 키나 조회 키로 보입니다.</b> 키나 시드 문구를 어떤 웹사이트에도 붙여넣지 마세요. 이 칸을 지우세요.", seed: "<b>단어들로 보이며, 시드 문구일 수 있습니다.</b> 시드 문구를 어떤 웹사이트에도 입력하지 마세요. 이 칸을 지우세요.", tex: "<b>TEX 주소</b>(투명 출처 전용, ZIP 320)로, 보통 거래소 입금 주소입니다. 투명 주소에서 보낸 자금만 받습니다.", t: "<b>투명 주소</b>(기존 t 주소). 잔액이 공개되며 양자 내성이 없습니다. NU8에서 양자 내성 투명 수신 주소가 추가되었고, 보유자가 직접 옮겨야 합니다.", zs: "<b>Sapling 주소.</b> NU8 이후 Sapling 풀은 입금이 막혀 있으니 새 자금을 보내지 마세요. 이미 Sapling에 있는 자금은 여전히 옮길 수 있으며, 2027년 1월 12일부터 Sapling 출금을 일시 중단하자는 제안이 있습니다.", zc: "<b>Sprout 주소</b>(2016년 차폐 풀). Sprout는 NU7부터 사용할 수 없습니다.", u: "<b>통합 주소.</b> 여러 풀의 수신 주소를 묶은 것으로, 최신 지갑이 가장 알맞은 것을 고릅니다. 기존 자금의 위치는 지갑에 따라 다르니 잔액 화면에서 Sapling, Orchard, Ironwood 금액을 확인하세요.", none: "Zcash 메인넷 주소 접두사로 인식되지 않습니다. 주소 전체를 복사했는지 확인하세요." },
      ru: { go: "Что делать", key: "<b>Похоже на приватный ключ или ключ просмотра, а не на адрес.</b> Никогда не вставляйте ключи и сид-фразы на сайты. Очистите это поле.", seed: "<b>Похоже на набор слов, возможно сид-фразу.</b> Никогда не вводите сид-фразу на сайтах. Очистите это поле.", tex: "<b>TEX-адрес</b> (только прозрачный источник, ZIP 320), обычно адрес для депозита на бирже. Принимает средства только с прозрачного адреса.", t: "<b>Прозрачный адрес</b> (устаревший t-адрес). Балансы публичны, и такие адреса не защищены от квантовых атак: NU8 добавил постквантовые прозрачные получатели, на которые держатели переводят средства сами.", zs: "<b>Адрес Sapling.</b> После NU8 пул Sapling закрыт для пополнений, поэтому не отправляйте сюда новые средства. Средства, уже находящиеся в Sapling, по-прежнему можно вывести; есть предложение приостановить вывод из Sapling с 12 января 2027 года.", zc: "<b>Адрес Sprout</b> (экранированный пул 2016 года). После NU7 средства в Sprout потратить нельзя.", u: "<b>Единый адрес.</b> Объединяет получателей для нескольких пулов, и актуальный кошелёк выбирает лучший. Где лежат ваши текущие средства, зависит от кошелька: проверьте суммы Sapling, Orchard или Ironwood на экране баланса.", none: "Не похоже на префикс адреса основной сети Zcash. Проверьте, что скопировали адрес полностью." },
      de: { go: "Was tun", key: "<b>Das sieht nach einem privaten Schlüssel oder Viewing Key aus, nicht nach einer Adresse.</b> Fügen Sie niemals Schlüssel oder Seed-Phrasen in eine Website ein. Leeren Sie dieses Feld.", seed: "<b>Das sieht nach Wörtern aus, möglicherweise eine Seed-Phrase.</b> Geben Sie niemals eine Seed-Phrase auf einer Website ein. Leeren Sie dieses Feld.", tex: "<b>TEX-Adresse</b> (nur transparente Quelle, ZIP 320), meist eine Einzahlungsadresse einer Börse. Sie nimmt nur Mittel von einer transparenten Adresse an.", t: "<b>Transparente Adresse</b> (klassische t-Adresse). Guthaben sind öffentlich, und diese Adressen sind nicht quantensicher: NU8 hat post-quantensichere transparente Empfänger eingeführt, auf die Halter selbst umziehen.", zs: "<b>Sapling-Adresse.</b> Seit NU8 nimmt der Sapling-Pool keine Einzahlungen mehr an, senden Sie also keine neuen Mittel hierher. Mittel, die bereits in Sapling liegen, lassen sich weiterhin abziehen; ein Vorschlag würde Sapling-Abhebungen ab dem 12. Januar 2027 aussetzen.", zc: "<b>Sprout-Adresse</b> (der abgeschirmte Pool von 2016). Sprout ist seit NU7 nicht mehr ausgebbar.", u: "<b>Unified Address.</b> Sie bündelt Empfänger für mehrere Pools, und eine aktuelle Wallet wählt den besten. Wo Ihre bestehenden Mittel liegen, hängt von Ihrer Wallet ab: Prüfen Sie im Guthaben die Beträge für Sapling, Orchard oder Ironwood.", none: "Kein bekanntes Adresspräfix des Zcash-Mainnets. Prüfen Sie, ob Sie die ganze Adresse kopiert haben." },
      fr: { go: "Que faire", key: "<b>Cela ressemble à une clé privée ou à une clé de visualisation, pas à une adresse.</b> Ne collez jamais de clés ni de phrases de récupération sur un site web. Videz ce champ.", seed: "<b>Cela ressemble à une suite de mots, peut-être une phrase de récupération.</b> Ne saisissez jamais une phrase de récupération sur un site web. Videz ce champ.", tex: "<b>Adresse TEX</b> (source transparente uniquement, ZIP 320), généralement une adresse de dépôt d’une plateforme d’échange. Elle n’accepte que des fonds venant d’une adresse transparente.", t: "<b>Adresse transparente</b> (ancienne adresse t). Les soldes sont publics et ces adresses ne résistent pas aux ordinateurs quantiques : NU8 a ajouté des récepteurs transparents post-quantiques vers lesquels les détenteurs migrent eux-mêmes.", zs: "<b>Adresse Sapling.</b> Depuis NU8, le pool Sapling n’accepte plus de dépôts : n’y envoyez pas de nouveaux fonds. Les fonds déjà dans Sapling peuvent encore en sortir, et une proposition suspendrait les retraits de Sapling à partir du 12 janvier 2027.", zc: "<b>Adresse Sprout</b> (le pool blindé de 2016). Sprout n’est plus dépensable depuis NU7.", u: "<b>Adresse unifiée.</b> Elle regroupe des récepteurs pour plusieurs pools, et un portefeuille à jour choisit le meilleur. L’emplacement de vos fonds existants dépend de votre portefeuille : vérifiez les montants Sapling, Orchard ou Ironwood sur l’écran de solde.", none: "Préfixe d’adresse du réseau principal Zcash non reconnu. Vérifiez que vous avez copié l’adresse entière." },
      sk: { go: "Čo robiť", key: "<b>Vyzerá to ako súkromný alebo zobrazovací kľúč, nie adresa.</b> Kľúče ani obnovovacie frázy nikdy nevkladajte na žiadny web. Vymažte toto pole.", seed: "<b>Vyzerá to ako slová, možno obnovovacia fráza.</b> Obnovovaciu frázu nikdy nezadávajte na žiadny web. Vymažte toto pole.", tex: "<b>Adresa TEX</b> (iba z transparentného zdroja, ZIP 320), zvyčajne vkladová adresa burzy. Prijíma prostriedky iba z transparentnej adresy.", t: "<b>Transparentná adresa</b> (pôvodná t-adresa). Zostatky sú verejné a tieto adresy nie sú odolné voči kvantovým počítačom: NU8 pridal postkvantové transparentné prijímače, na ktoré si držitelia prostriedky presúvajú sami.", zs: "<b>Adresa Sapling.</b> Od NU8 pool Sapling neprijíma vklady, nové prostriedky sem neposielajte. Tie, ktoré v Saplingu už sú, sa stále dajú presunúť preč. Je navrhnuté pozastaviť výbery zo Saplingu od 12. januára 2027.", zc: "<b>Adresa Sprout</b> (tienený pool z roku 2016). Prostriedky v Sproute sa od NU7 nedajú minúť.", u: "<b>Zjednotená adresa (unified address).</b> Spája prijímače pre viacero poolov a aktuálna peňaženka vyberie najlepší. Kde sú vaše súčasné prostriedky, závisí od peňaženky: v prehľade zostatku pozrite sumy pre Sapling, Orchard a Ironwood.", none: "Toto nie je známa predpona adresy v hlavnej sieti Zcash. Skontrolujte, či ste skopírovali celú adresu." },
      cs: { go: "Co dělat", key: "<b>Vypadá to jako soukromý nebo zobrazovací klíč, ne adresa.</b> Klíče ani obnovovací fráze nikdy nevkládejte na žádný web. Vymažte toto pole.", seed: "<b>Vypadá to jako slova, možná obnovovací fráze.</b> Obnovovací frázi nikdy nezadávejte na žádný web. Vymažte toto pole.", tex: "<b>Adresa TEX</b> (jen z transparentního zdroje, ZIP 320), obvykle vkladová adresa burzy. Přijímá prostředky jen z transparentní adresy.", t: "<b>Transparentní adresa</b> (původní t-adresa). Zůstatky jsou veřejné a tyto adresy nejsou odolné vůči kvantovým počítačům: NU8 přidal postkvantové transparentní přijímače, na které si držitelé prostředky přesouvají sami.", zs: "<b>Adresa Sapling.</b> Od NU8 pool Sapling nepřijímá vklady, nové prostředky sem neposílejte. Ty, které v Saplingu už jsou, lze stále přesunout pryč. Je navrženo pozastavit výběry ze Saplingu od 12. ledna 2027.", zc: "<b>Adresa Sprout</b> (stíněný pool z roku 2016). Prostředky ve Sproutu od NU7 nelze utratit.", u: "<b>Sjednocená adresa (unified address).</b> Spojuje přijímače pro několik poolů a aktuální peněženka vybere nejlepší. Kde jsou vaše současné prostředky, závisí na peněžence: v přehledu zůstatku se podívejte na částky pro Sapling, Orchard a Ironwood.", none: "Tohle není známá předpona adresy v hlavní síti Zcash. Zkontrolujte, že jste zkopírovali celou adresu." },
    }[document.documentElement.lang.slice(0, 2)] || null;
    const inp = $("#addrIn"), out = $("#addrOut");
    const RX = [[/^(sk|secret-extended-key|zxviews|[KL5][1-9A-HJ-NP-Za-km-z]{50})/i, "key", null], [/^\S+( \S+){3,}/, "seed", null], [/^tex1/, "tex", "exchange"], [/^t[13]/, "t", "transparent"], [/^zs1/, "zs", "sapling"], [/^zc/, "zc", "unsure"], [/^(u|zu|tu)1/, "u", "unsure"]];
    if (T) {
      inp.addEventListener("input", () => {
        const v = inp.value.trim(); if (!v) { out.innerHTML = ""; return; }
        const h = RX.find(([re]) => re.test(v));
        out.innerHTML = `<p style="margin:0${h && !h[2] ? ";color:var(--bad)" : ""}">${h ? T[h[1]] : T.none}${h && h[2] ? ` <a class="textlink" href="#nu8" data-tab="${h[2]}">${T.go}</a>` : ""}</p>`;
      });
      out.addEventListener("click", (e) => { const a = e.target.closest("[data-tab]"); if (a) { const b = document.getElementById("nu8t-" + a.dataset.tab); if (b) b.click(); } });
    }
  }

  /* ---------- glossary tooltips: first mention of each term per page ---------- */
  if (!/glossary\.html$/.test(location.pathname) && $("main") && /^en/.test(document.documentElement.lang)) {
    fetch("data/glossary.json").then((r) => r.ok ? r.json() : []).then((G) => {
      const esc = (x) => x.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
      // Skip terms inside proper names: Shielded Labs, Zcash Shielded Assets.
      const entries = G.flatMap((g) => g.terms.map((t) => ({ t, d: g.d, id: g.id, rx: new RegExp("(^|[^\\w-])(" + esc(t) + ")(?![\\w-]|\\s+(?:Labs|Assets)\\b)", /^[A-Z0-9-]+$/.test(t) || /[A-Z].*[A-Z]/.test(t) ? "" : "i") })));
      const used = new Set(); let count = 0;
      const walker = document.createTreeWalker($("main"), NodeFilter.SHOW_TEXT, { acceptNode: (n) => {
        const p = n.parentElement; if (!p || !n.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
        return p.closest("a, button, h1, h2, h3, h4, nav, script, style, code, .gl, .eyebrow, .k, .side, .stat, .rp-k, svg, .chart, .tip, th, .eco-t, .steps, label, select, .marks, sup") ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT; } });
      const nodes = []; while (walker.nextNode()) nodes.push(walker.currentNode);
      for (const n of nodes) {
        if (count >= 14) break;
        for (const e of entries) {
          if (used.has(e.d) || count >= 14) continue;
          const m = e.rx.exec(n.nodeValue); if (!m) continue;
          const start = m.index + m[1].length, word = m[2];
          const after = n.splitText(start); after.splitText(word.length);
          const span = document.createElement("span"); span.className = "gl"; span.tabIndex = 0; span.dataset.d = e.d; if (e.id) span.dataset.g = e.id; span.textContent = word;
          span.setAttribute("aria-label", word + ": " + e.d);
          after.replaceWith(span); used.add(e.d); count++;
          break;
        }
      }
      let tipEl = null;
      const show = (el) => {
        tipEl = tipEl || Object.assign(document.createElement("div"), { className: "gl-tip", role: "tooltip" });
        tipEl.innerHTML = `${el.dataset.d}<a href="glossary.html${el.dataset.g ? "#" + el.dataset.g : ""}">Glossary →</a>`; document.body.appendChild(tipEl);
        const r = el.getBoundingClientRect(), vw = document.documentElement.clientWidth, w = Math.min(320, vw - 24);
        tipEl.style.width = w + "px"; tipEl.style.left = Math.max(12, Math.min(r.left + r.width / 2 - w / 2, vw - w - 12)) + scrollX + "px";
        const above = r.top > tipEl.offsetHeight + 16; tipEl.style.top = (above ? r.top - tipEl.offsetHeight - 10 : r.bottom + 10) + scrollY + "px";
        tipEl.classList.add("on");
      };
      const hide = () => tipEl && tipEl.classList.remove("on");
      $$(".gl").forEach((el) => {
        el.addEventListener("mouseenter", () => show(el)); el.addEventListener("focus", () => show(el));
        el.addEventListener("mouseleave", () => setTimeout(() => { if (!tipEl.matches(":hover")) hide(); }, 120)); el.addEventListener("blur", () => setTimeout(hide, 150));
        el.addEventListener("click", (ev) => { ev.stopPropagation(); tipEl && tipEl.classList.contains("on") ? hide() : show(el); });
      });
      document.addEventListener("click", (ev) => { if (!ev.target.closest(".gl-tip")) hide(); });
      document.addEventListener("keydown", (ev) => { if (ev.key === "Escape") hide(); });
    }).catch(() => {});
  }

  /* ---------- site search ---------- */
  const sb = $(".search-btn"), sd = $("#srch");
  if (sb && sd) {
    let IDX = null, sel = 0;
    const q = $("#srchQ"), R = $("#srchR");
    const escH = (x) => x.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
    const open = async () => {
      sd.hidden = false; document.body.style.overflow = "hidden"; q.value = ""; R.innerHTML = '<li class="srch-hint">Type to search every page, FAQ answer and glossary term.</li>'; q.focus();
      if (!IDX) IDX = await fetch("data/search.json").then((r) => r.json()).catch(() => []);
    };
    const close = () => { sd.hidden = true; document.body.style.overflow = ""; sb.focus(); };
    const run = () => {
      const words = q.value.toLowerCase().split(/\s+/).filter((w) => w.length > 1);
      if (!words.length || !IDX) { R.innerHTML = ""; return; }
      const lang = document.documentElement.lang || "en";
      const res = IDX.map((d) => {
        if ((d.l || "en") !== lang) return null; // results in the page's language only
        const h = d.h.toLowerCase(), t = d.t.toLowerCase(); let sc = 0;
        const kk = (d.k || "").toLowerCase(); for (const w of words) { const ih = h.indexOf(w), it = t.indexOf(w); if (ih < 0 && it < 0 && !kk.includes(w)) return null; sc += (ih >= 0 ? 10 + (ih === 0 ? 5 : 0) : 0) + (it >= 0 ? 2 + Math.min(4, t.split(w).length - 1) : 0); }
        if (!d.u.includes("#") && !/faq|glossary/.test(d.u)) sc += 1;
        const pt = d.p.toLowerCase();
        if (d.k) { const k = d.k.toLowerCase(); if (words.every((w) => k.includes(w))) sc += 22; }  // page search terms
        for (const w of words) { if (pt.includes(w)) sc += 6; if (new RegExp("\\b" + w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "\\b").test(h)) sc += 4; }  // page title and whole-word heading matches
        return { d, sc };
      }).filter(Boolean).sort((a, b) => b.sc - a.sc).slice(0, 12);
      const rx = new RegExp("(" + words.map((w) => w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|") + ")", "gi");
      const snip = (t) => { const i = Math.max(0, t.toLowerCase().indexOf(words[0]) - 60); return (i ? "…" : "") + t.slice(i, i + 170) + (t.length > i + 170 ? "…" : ""); };
      sel = 0;
      R.innerHTML = res.length ? res.map((r, i) => `<li role="option" aria-selected="${i === 0}"><a href="${r.d.u}"><span class="srch-p">${escH(r.d.p)}</span><b>${escH(r.d.h).replace(rx, "<mark>$1</mark>")}</b><span class="srch-t">${escH(snip(r.d.t)).replace(rx, "<mark>$1</mark>")}</span></a></li>`).join("") : '<li class="srch-hint">No matches. Try a simpler word, or browse the <a href="glossary.html">glossary</a>.</li>';
    };
    const move = (d) => { const items = $$("li[role=option]", R); if (!items.length) return; items[sel].setAttribute("aria-selected", "false"); sel = (sel + d + items.length) % items.length; items[sel].setAttribute("aria-selected", "true"); items[sel].scrollIntoView({ block: "nearest" }); };
    sb.addEventListener("click", open);
    q.addEventListener("input", run);
    q.addEventListener("keydown", (e) => {
      if (e.key === "ArrowDown") { e.preventDefault(); move(1); } else if (e.key === "ArrowUp") { e.preventDefault(); move(-1); }
      else if (e.key === "Enter") { const a = $$("li[role=option] a", R)[sel]; if (a) location.href = a.href; }
    });
    sd.addEventListener("click", (e) => { if (e.target === sd) close(); });
    sd.addEventListener("keydown", (e) => { // keep Tab inside the dialog
      if (e.key !== "Tab") return;
      const f = [q, ...R.querySelectorAll("a")], i = f.indexOf(document.activeElement);
      if (e.shiftKey && i <= 0) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && i === f.length - 1) { e.preventDefault(); f[0].focus(); }
    });
    R.addEventListener("click", (e) => { if (e.target.closest("a")) { sd.hidden = true; document.body.style.overflow = ""; } });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && !sd.hidden) close();
      else if (e.key === "/" && sd.hidden && !/input|textarea|select/i.test(document.activeElement.tagName)) { e.preventDefault(); open(); }
    });
  }

  /* ---------- scroll reveal (progressive: content is visible without JS) ---------- */
  if ("IntersectionObserver" in window && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
    const els = $$(".sec-head, .card, .chart-card, .dcase, .eco-g, .gsteps > li, .thesis > div, .statstrip, .start, .report, .tbl-wrap, .feed li").filter((e) => e.getBoundingClientRect().top > innerHeight * 0.9);
    els.forEach((e) => e.classList.add("rv"));
    const io = new IntersectionObserver((ents) => ents.forEach((en) => { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } }), { rootMargin: "0px 0px -8% 0px" });
    els.forEach((e) => io.observe(e));
  }

  /* ---------- decorative burst (echoes z.cash hero line art) ---------- */
  $$(".burst").forEach((el) => {
    const n = Math.round((+el.dataset.lines || 120) * 0.6), ns = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(ns, "svg");
    svg.setAttribute("viewBox", "-100 -100 200 200"); svg.setAttribute("aria-hidden", "true");
    let seed = 7; const rnd = () => ((seed = (seed * 9301 + 49297) % 233280) / 233280);
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2 + rnd() * 0.02, r0 = 38 + rnd() * 10, r1 = 74 + rnd() * 26;
      const l = document.createElementNS(ns, "line"), gold = i % 23 === 5, grey = !gold && rnd() < 0.38;
      l.setAttribute("x1", (Math.cos(a) * r0).toFixed(2)); l.setAttribute("y1", (Math.sin(a) * r0).toFixed(2));
      l.setAttribute("x2", (Math.cos(a) * r1).toFixed(2)); l.setAttribute("y2", (Math.sin(a) * r1).toFixed(2));
      l.setAttribute("stroke", gold ? "#F3B724" : grey ? "#9a9294" : "#271219");
      l.setAttribute("stroke-width", gold ? "1.1" : (0.45 + rnd() * 0.5).toFixed(2));
      l.setAttribute("stroke-linecap", "round");
      l.style.setProperty("--d", (i % 12) * 40 + "ms");
      svg.appendChild(l);
    }
    el.appendChild(svg);
  });

  /* ---------- code texture for dark bands ---------- */
  $$(".codebg").forEach((el) => {
    const src = `// Orchard action circuit — value commitment
let v_net = self.v_old - self.v_new;
let magnitude_sign = v_net.magnitude_sign();
let cv_net = ValueCommitment::derive(v_net, rcv);
assert_eq!(anchor, merkle_path.root(cm_old));
let nf_old = note.nullifier(&fvk);
let rk = ak.randomize(&alpha);
// spend authority — redpallas
let sig = sk.randomize(&alpha).sign(rng, &sighash);
let note_commitment = NoteCommitment::derive(g_d, pk_d, v, rho, psi, rcm);
pub fn verify_proof(&self, vk: &VerifyingKey, instances: &[Instance]) -> Result<(), Error>
// Halo 2: no trusted setup. recursive proof composition.
let (proof, instance) = Circuit::prove(&pk, &[circuit], &mut transcript)?;
`;
    el.textContent = Array(14).fill(src).join("\n");
  });

  /* ---------- live data ---------- */
  const EXPLORER = "https://mainnet.zcashexplorer.app/api/v1";
  const CG = "https://api.coingecko.com/api/v3";
  async function getJSON(url, ms = 9000) {
    const key = "zir:" + url;
    try {
      const hit = sessionStorage.getItem(key);
      if (hit) { const { t, d } = JSON.parse(hit); if (Date.now() - t < 90_000) return d; }
    } catch (_) {} // Storage can be blocked even when requests are allowed.
    const ctl = new AbortController(); const tm = setTimeout(() => ctl.abort(), ms);
    try {
      // Private previews require their own session for data files. Never send it to external APIs.
      const r = await fetch(url, { signal: ctl.signal, referrerPolicy: "no-referrer", credentials: "same-origin" });
      if (!r.ok) throw new Error(r.status);
      const d = await r.json();
      try { sessionStorage.setItem(key, JSON.stringify({ t: Date.now(), d })); } catch (_) {}
      return d;
    } finally { clearTimeout(tm); }
  }
  /* share one in-flight request per URL, so sections that load together fetch once */
  const inflight = new Map();
  window.ZGET = (url, ms) => {
    if (!inflight.has(url)) inflight.set(url, getJSON(url, ms).finally(() => setTimeout(() => inflight.delete(url), 0)));
    return inflight.get(url);
  };

  /* "3 h ago" style age of a timestamp */
  function ageText(t) {
    const h = (Date.now() - Date.parse(t)) / 36e5;
    return h < 1 ? Math.max(1, Math.round(h * 60)) + " min ago" : h < 48 ? Math.round(h) + " h ago" : Math.round(h / 24) + " days ago";
  }
  /* If the hourly refresh has stopped, say so on every page rather than show old archives silently */
  function staleNotice(t) {
    if (!t || Date.now() - Date.parse(t) < 6 * 36e5 || document.getElementById("staleNote")) return;
    const n = document.createElement("div");
    n.id = "staleNote"; n.className = "stale-note"; n.setAttribute("role", "status");
    const h = Math.round((Date.now() - Date.parse(t)) / 36e5), d = Math.round(h / 24);
    const T = {
      en: `This site's hourly data refresh last ran ${ageText(t)}. Live prices still load directly, but charts and archives may be out of date. <a href="about.html#method">How data is updated</a>`,
      es: `La actualización horaria de datos de este sitio se ejecutó por última vez hace ${h < 48 ? h + " h" : d + " días"}. Los precios en vivo siguen cargando, pero los gráficos pueden estar desactualizados.`,
      pt: `A atualização horária de dados deste site rodou pela última vez há ${h < 48 ? h + " h" : d + " dias"}. Os preços ao vivo continuam carregando, mas os gráficos podem estar desatualizados.`,
      tr: `Bu sitenin saatlik veri güncellemesi en son ${h < 48 ? h + " saat" : d + " gün"} önce çalıştı. Canlı fiyatlar yüklenmeye devam ediyor, ancak grafikler güncel olmayabilir.`,
      zh: `本站每小时的数据更新上次运行于 ${h < 48 ? h + " 小时" : d + " 天"}前。实时价格仍会直接加载，但图表可能已过时。`,
      ja: `このサイトの毎時データ更新が最後に実行されたのは ${h < 48 ? h + " 時間" : d + " 日"}前です。リアルタイム価格は引き続き読み込まれますが、チャートは古い可能性があります。`,
      ko: `이 사이트의 시간별 데이터 갱신이 마지막으로 실행된 지 ${h < 48 ? h + "시간" : d + "일"} 지났습니다. 실시간 가격은 계속 불러오지만 차트는 최신이 아닐 수 있습니다.`,
      ru: `Ежечасное обновление данных сайта последний раз выполнялось ${h < 48 ? h + " ч" : d + " дн."} назад. Текущие цены по-прежнему загружаются, но графики могут быть устаревшими.`,
      de: `Die stündliche Datenaktualisierung dieser Seite lief zuletzt vor ${h < 48 ? h + " Std." : d + " Tagen"}. Live-Kurse laden weiterhin, Diagramme können jedoch veraltet sein.`,
      fr: `La mise à jour horaire des données de ce site a tourné pour la dernière fois il y a ${h < 48 ? h + " h" : d + " jours"}. Les prix en direct se chargent toujours, mais les graphiques peuvent être obsolètes.`,
      sk: `Hodinová aktualizácia dát tohto webu naposledy prebehla pred ${h < 48 ? h + " h" : d + " dňami"}. Živé ceny sa stále načítavajú, ale grafy môžu byť zastarané.`,
      cs: `Hodinová aktualizace dat tohoto webu naposledy proběhla před ${h < 48 ? h + " h" : d + " dny"}. Živé ceny se stále načítají, ale grafy mohou být zastaralé.`,
    };
    n.innerHTML = T[document.documentElement.lang.slice(0, 2)] || T.en;
    const main = document.querySelector("main"); if (main) main.prepend(n);
  }

  let livePromise;
  function loadLive() {
    if (livePromise) return livePromise;
    livePromise = (async () => {
      const [snap, cg, pools, bc, info] = await Promise.allSettled([
        getJSON("data/live.json"),
        getJSON(`${CG}/coins/zcash?localization=false&tickers=false&community_data=false&developer_data=false&sparkline=false`),
        getJSON(`${EXPLORER}/pools`),
        getJSON("https://api.blockchair.com/zcash/stats"),
        getJSON(`${EXPLORER}/blockchain-info`),
      ]);
      const L = snap.status === "fulfilled" ? { ...snap.value } : {};
      L.sources = { market: "snapshot", chain: "snapshot" };
      if (cg.status === "fulfilled") {
        const m = cg.value.market_data;
        Object.assign(L, {
          price: m.current_price.usd, chg24: m.price_change_percentage_24h, chg7: m.price_change_percentage_7d,
          chg30: m.price_change_percentage_30d, chg1y: m.price_change_percentage_1y, mcap: m.market_cap.usd,
          rank: cg.value.market_cap_rank, vol24: m.total_volume.usd, ath: m.ath.usd, ath_date: m.ath_date.usd,
          ath_chg: m.ath_change_percentage.usd, high52: null, price_btc: m.current_price.btc, market_time: m.last_updated || new Date().toISOString(),
        });
        L.sources.market = "live";
      }
      if (pools.status === "fulfilled") {
        const p = pools.value, by = {};
        p.pools.forEach((x) => (by[x.id] = x.value_zat / ZAT));
        Object.assign(L, {
          height: p.height, supply: p.supply_zat / ZAT, shielded: p.shielded_zat / ZAT, removed: p.removed_zat / ZAT,
          pools: by, pool_notes: Object.fromEntries(p.pools.map((x) => [x.id, x.note])), chain_time: new Date().toISOString(),
        });
        L.sources.chain = "live";
      }
      if (bc.status === "fulfilled") {
        const d = bc.value.data;
        Object.assign(L, { blocks24: d.blocks_24h, tx24: d.transactions_24h, hashrate: +d.hashrate_24h, nodes: d.nodes,
          fee_med_usd: d.median_transaction_fee_24h / 1e8 * d.market_price_usd, fee_avg_usd: d.average_transaction_fee_24h / 1e8 * d.market_price_usd, chain_size: d.blockchain_size,
          addresses: d.hodling_addresses });
      }
      if (info.status === "fulfilled") { L.difficulty = info.value.difficulty; L.build = info.value.build; }
      // derived
      if (L.supply) {
        const circ = L.supply - (L.pools?.lockbox || 0) - (L.pools?.fdldf || 0);
        L.circ = circ; L.pct_mined = (L.supply / 21e6) * 100;
        if (L.shielded) L.pct_shielded = (L.shielded / L.supply) * 100;
        if (L.price) L.fdv = L.price * 21e6;
      }
      return L;
    })();
    return livePromise;
  }
  window.ZLIVE = loadLive;

  const RENDER = {
    price: (L) => fmt.usd(L.price, 2),
    price0: (L) => fmt.usd(L.price),
    chg24: (L) => fmt.signed(L.chg24), chg7: (L) => fmt.signed(L.chg7), chg30: (L) => fmt.signed(L.chg30), chg1y: (L) => fmt.signed(L.chg1y),
    mcap: (L) => fmt.compact(L.mcap, "$"), fdv: (L) => fmt.compact(L.fdv, "$"), vol24: (L) => fmt.compact(L.vol24, "$"),
    rank: (L) => (L.rank ? "#" + L.rank : "—"),
    inflation_1y: (L) => (L.issuance_1y != null && L.supply > 0 ? fmt.pct(100 * L.issuance_1y / L.supply, 2) : "—"),
    shielded_usd: (L) => (L.shielded != null && L.price > 0 ? fmt.compact(L.shielded * L.price, "$") : "—"),
    btc_share: (L) => (L.mcap > 0 && L.btc_mcap > 0 && Math.abs(Date.now() - Date.parse(L.btc_time)) < 6 * 36e5
      ? fmt.pct(L.mcap / L.btc_mcap * 100, 2) : "—"),
    ath: (L) => fmt.usd(L.ath), ath_chg: (L) => fmt.signed(L.ath_chg, 0), ath_chg_abs: (L) => (L.ath_chg != null ? Math.abs(L.ath_chg).toFixed(0) + "%" : "—"),
    below_peak26: (L) => (L.price ? Math.round((1 - L.price / 1650) * 100) + "%" : "—"), /* vs the ≈$1,650 daily-close peak of 27 Sep 2026 */
    supply: (L) => fmt.compact(L.supply), supply_full: (L) => fmt.zec(L.supply), circ: (L) => fmt.compact(L.circ),
    pct_mined: (L) => fmt.pct(L.pct_mined), remaining: (L) => fmt.compact(21e6 - L.supply),
    shielded: (L) => fmt.compact(L.shielded), shielded_full: (L) => fmt.zec(L.shielded), pct_shielded: (L) => fmt.pct(L.pct_shielded),
    transparent: (L) => fmt.compact(L.pools?.transparent),
    pct_transparent: (L) => (L.pools?.transparent && L.supply ? fmt.pct(L.pools.transparent / L.supply * 100) : "—"),
    ironwood: (L) => fmt.compact(L.pools?.ironwood), orchard: (L) => fmt.compact(L.pools?.orchard), sapling: (L) => fmt.compact(L.pools?.sapling), sapling_usd: (L) => (L.pools?.sapling != null && L.price ? "≈$" + Math.round(L.pools.sapling * L.price / 1e6) + "M at today’s price" + (L.supply ? " · " + (100 * L.pools.sapling / L.supply).toFixed(1) + "% of supply" : "") : "live, public Zebra node"),
    pct_ironwood_sh: (L) => (L.pools?.ironwood && L.shielded ? pc(Math.round(L.pools.ironwood / L.shielded * 100)) : "—"),
    sprout: (L) => fmt.compact(L.pools?.sprout), lockbox: (L) => fmt.zec(L.pools?.lockbox), lockbox_c: (L) => fmt.compact(L.pools?.lockbox),
    lockbox_usd: (L) => fmt.compact((L.pools?.lockbox || 0) * L.price, "$"),
    zcg_runway: (L) => (L.price ? "about " + (6 * L.price / 1300).toFixed(1) + " years" : "—"),
    fdldf_c: (L) => fmt.int(L.pools?.fdldf), fdldf_usd: (L) => fmt.compact((L.pools?.fdldf || 0) * L.price, "$"), lockbox_i: (L) => fmt.int(L.pools?.lockbox),
    ccf_bal: (L) => (L.ccf_bal != null ? fmt.int(L.ccf_bal) : "—"),
    ccf_usd: (L) => (L.ccf_bal != null && L.price ? fmt.compact(L.ccf_bal * L.price, "$") : "—"),
    ccf_cover: (L) => (L.ccf_bal != null && L.price ? Math.floor(L.ccf_bal * L.price / 5867425) + "×" : "—"),
    lockboxes_all: (L) => fmt.int((L.pools?.lockbox || 0) + (L.pools?.fdldf || 0)),
    fdldf: (L) => fmt.zec(L.pools?.fdldf), removed: (L) => fmt.zec(L.removed, 2),
    height: (L) => fmt.int(L.height), blocks24: (L) => fmt.int(L.blocks24), tx24: (L) => fmt.int(L.tx24),
    hashrate: (L) => (L.hashrate ? (L.hashrate / 1e9).toFixed(1) + " GSol/s" : "—"),
    nodes: (L) => fmt.int(L.nodes), fee_med_usd: (L) => (L.fee_med_usd != null ? "$" + L.fee_med_usd.toFixed(3) : "—"),
    chain_size: (L) => (L.chain_size ? (L.chain_size / 1e9).toFixed(0) + " GB" : "—"),
    blocktime: (L) => (L.blocks24 ? dec((86400 / L.blocks24).toFixed(1)) + " s" : "—"),
    market_time: (L) => (L.market_time ? new Date(L.market_time).toLocaleString("en-GB", { dateStyle: "medium", timeStyle: "short", timeZone: "UTC" }) + " UTC" : "—"),
    sources: (L) => (L.sources.market === "live" && L.sources.chain === "live" ? "live" : "snapshot" + (L.snapshot_time ? " from " + ageText(L.snapshot_time) : "")),
  };
  window.ZRENDER = RENDER;

  if ($("[data-live]")) {
    $$("[data-live]").forEach((e) => { if (e.textContent.trim() === "—" || e.textContent.trim() === "") e.classList.add("skeleton"); });
    loadLive().then((L) => {
      $$("[data-live]").forEach((el) => {
        const f = RENDER[el.dataset.live]; if (!f) return;
        const value = f(L);
        el.classList.remove("skeleton");
        // Keep the dated figure from the build if its feed is missing or stale.
        if ((!value || value === "—") && el.dataset.asof && el.textContent !== "—") {
          const stamp = new Date(el.dataset.asof);
          const locale = LOC === "en-US" ? "en-GB" : LOC;
          const label = stamp.toLocaleString(locale, { dateStyle: "medium", timeStyle: "short", timeZone: "UTC" }) + " UTC";
          if (el.dataset.live === "btc_share") {
            const link = el.closest("a");
            const when = document.createElement("small");
            when.textContent = stamp.toLocaleDateString(locale, { day: "numeric", month: "short", timeZone: "UTC" });
            link.append(when);
            link.title += " · " + label;
          } else {
            el.title = label;
          }
          return;
        }
        el.textContent = value;
        if (el.dataset.live === "sources") { const live = el.textContent === "live"; el.classList.add("fresh", live ? "is-live" : "is-snap"); el.title = live ? "Fetched from public APIs just now" : "A live source was unreachable; showing the last saved snapshot"; const T = { es: ["en vivo", "copia guardada"], pt: ["ao vivo", "cópia salva"], tr: ["canlı", "kayıtlı kopya"], sk: ["naživo", "uložená kópia"], cs: ["živě", "uložená kopie"] }[document.documentElement.lang.slice(0, 2)]; if (T) { el.textContent = T[live ? 0 : 1]; el.title = ""; } }
        if (/^chg|^ath_chg$/.test(el.dataset.live)) {
          const v = L[el.dataset.live]; el.classList.toggle("up", v >= 0); el.classList.toggle("down", v < 0);
        }
      });
      window.ZLAST = L; document.dispatchEvent(new CustomEvent("zlive", { detail: L }));
      renderPools(L); renderWeek(L);
      staleNotice(L.snapshot_time);
    });
  }

  /* ---------- this week in numbers: 7-day change, any [data-week] element ---------- */
  async function renderWeek(L) {
    const els = document.querySelectorAll("[data-week]"); if (!els.length) return;
    const [H, PX, BX, DV, MK, EC] = await Promise.all([window.ZGET("data/history.json").catch(() => null), window.ZGET("data/price.json").catch(() => null),
      window.ZGET("data/price_btc.json").catch(() => null), window.ZGET("data/derivs.json").catch(() => null), window.ZGET("data/markets.json").catch(() => null),
      fetch("data/zcsh-zec-daily.csv").then(r => r.ok ? r.text() : "").catch(() => "")]);
    if (!H) return;
    const D = 864e5, now = Date.now();
    const before = (ser, t) => { let r = null; for (const p of ser || []) { if (p[0] <= t) r = p; else break; } return r; };
    const ago = (ser, days, end) => before(ser, (end || now) - days * D);
    const last = (ser) => (ser && ser.length ? ser[ser.length - 1] : null);
    const rows = [];
    // d1: the latest reading 20h–72h before this one (daily datasets); price uses CoinGecko's own 24h change
    const day = (ser, end) => { const p = before(ser, (end || now) - 0.83 * D); return p && p[0] >= (end || now) - 3 * D ? [p[0], p[1], (end || now) - p[0]] : null; };
    const add = (name, cur, prev, unit, note, d1) => { if (cur == null || !prev) return; rows.push({ name, cur, prev: prev[1], t: prev[0], unit, note, d1: d1 ? d1[1] : null, d1t: d1 && d1[2] > 1.5 * D ? d1[0] : null }); };
    const P = L.pools || {};
    if (PX) add("Price", L.price, ago(PX, 7), "usd", "", L.chg24 != null ? [0, L.price / (1 + L.chg24 / 100)] : null);
    add("Issued supply", L.supply, ago(H.total, 7), "zec", "", day(H.total));
    add("Shielded, all pools", L.shielded, ago(H.shielded, 7), "zec", "", day(H.shielded));
    add("Ironwood", P.ironwood, ago(H.ironwood, 7), "zec", "", day(H.ironwood));
    add("Sapling", P.sapling, ago(H.sapling, 7), "zec", "", day(H.sapling));
    add("Orchard", P.orchard, ago(H.orchard, 7), "zec", "", day(H.orchard));
    add("Transparent", P.transparent, ago(H.transparent, 7), "zec", "", day(H.transparent));
    const pq = last(H.pq); if (pq) add("In post-quantum addresses", pq[1], ago(H.pq, 7, pq[0]) || H.pq[0], "zec", "since NU8", day(H.pq, pq[0]));
    const ns = last(H.nsm); if (ns) add("Removed by the fee burn (NSM)", ns[1], ago(H.nsm, 7, ns[0]), "zec2", "", day(H.nsm, ns[0]));
    const hr = last(H.hashrate); if (hr) add("Hashrate", hr[1], ago(H.hashrate, 7, hr[0]) || before(H.hashrate, hr[0] - 1), "hash", "", day(H.hashrate, hr[0]));
    const bx = last(BX); if (bx) add("ZEC priced in bitcoin", bx[1], ago(BX, 7, bx[0]), "btc", "daily close", day(BX, bx[0]));
    const etf = (EC || "").trim().split("\n").slice(1).map(l => l.split(",")).filter(r => r.length > 1 && +r[1]).map(r => [Date.parse(r[0] + "T00:00:00Z"), +r[1]]);
    const el = last(etf); if (el) add("Held by the Zcash ETF (ZCSH)", el[1], ago(etf, 7, el[0]), "zec", "our estimate, as of " + new Date(el[0]).toLocaleDateString("en-GB", { day: "numeric", month: "short", timeZone: "UTC" }), day(etf, el[0]));
    const oi = ((DV && DV.hist_okx_hl) || []).map(r => [Date.parse(r[0] + "T00:00:00Z"), r[1]]);
    const ol = last(oi); if (ol) add("Futures open interest (OKX + Hyperliquid)", ol[1], ago(oi, 7, ol[0]), "zec", "", day(oi, ol[0]));
    const fd = ((DV && DV.fund_hist) || []).map(r => [Date.parse(r[0] + "T00:00:00Z"), r[1]]);
    const fl = last(fd); if (fl) add("Futures funding, annualized (OI-weighted)", fl[1], ago(fd, 7, fl[0]), "apr", "OKX + Hyperliquid", day(fd, fl[0]));
    const dp = ((MK && MK.depth_hist) || []).map(r => [Date.parse(r[0] + "T00:00:00Z"), r[1] + r[2]]);
    const dl = last(dp); if (dl) add("Order-book depth, ±2% (dollar markets)", dl[1], ago(dp, 7, dl[0]), "usd0", "daily", day(dp, dl[0]));
    const f = (v, u) => u === "apr" ? v.toFixed(1) + "%" : u === "usd0" ? "$" + (v / 1e6).toFixed(1) + "M" : u === "btc" ? v.toFixed(5) + " BTC" : u === "usd" ? fmt.usd(v) : u === "hash" ? (v / 1e9).toFixed(1) + " GSol/s" : u === "zec2" ? v.toLocaleString("en-US", { maximumFractionDigits: 1 }) + " ZEC" : fmt.int(v) + " ZEC";
    const dz = (r) => { const d = r.cur - r.prev; if (r.unit === "apr") return (d >= 0 ? "+" : "−") + Math.abs(d).toFixed(1) + " pts"; if (r.unit === "usd" || r.unit === "usd0" || r.unit === "hash" || r.unit === "btc") return ""; const a = Math.abs(d);
      return (d >= 0 ? "+" : "−") + (r.unit === "zec2" ? a.toLocaleString("en-US", { maximumFractionDigits: 1 }) : fmt.int(a)) + " ZEC"; };
    const pc = (r) => r.unit === "apr" ? "" : r.prev ? fmt.signed((r.cur / r.prev - 1) * 100, Math.abs(r.cur / r.prev - 1) < 0.01 ? 2 : 1) : "";
    const d1 = (r) => { if (r.d1 == null) return `<td class="n mono muted" data-l="24h">—</td>`; const x = { ...r, prev: r.d1 }; const v = r.unit === "apr" ? dz(x) : pc(x) || dz(x);
      const since = r.d1t ? `<span class="wk-abs">since ${new Date(r.d1t).toLocaleDateString("en-GB", { day: "numeric", month: "short", timeZone: "UTC" })}</span>` : "";
      return `<td class="n mono ${r.cur < r.d1 ? "neg" : r.cur > r.d1 ? "pos" : ""}" data-l="24h">${v}${since}</td>`; };
    const body = rows.map(r => { const neg = r.cur < r.prev;
      return `<tr><th>${r.name}${r.note ? ` <span class="muted small">(${r.note})</span>` : ""}</th><td class="n mono" data-l="Now">${f(r.cur, r.unit)}</td>${d1(r)}<td class="n mono ${neg ? "neg" : "pos"}" data-l="7 days">${pc(r) || dz(r)}${pc(r) && dz(r) ? `<span class="wk-abs">${dz(r)}</span>` : ""}</td><td class="mono small">${fmt.date(r.t)}</td></tr>`; }).join("");
    const html = `<div class="wk-h"><span class="up-k">This week in numbers</span><span class="ps-meta">Change over 24 hours and over about 7 days; dates vary by dataset</span></div>
      <div class="tbl-wrap"><table class="data wk-t"><thead><tr><th>Metric</th><th class="n">Now</th><th class="n">24h</th><th class="n">7 days</th><th>7 days vs</th></tr></thead><tbody>${body}</tbody></table></div>
      <p class="ps-f">24h = change since the latest daily reading 20–72 hours earlier (CoinGecko's 24h figure for price); when that reading is more than 36 hours old, its date is shown. "—" means no such reading. Now = live price and pool balances; post-quantum, fee-burn and hashrate figures are their latest dataset readings. Sources: CoinGecko, a public Zebra node, ZecHub's dataset, Grayscale (ETF), OKX and Hyperliquid (open interest), CoinGecko exchange tickers (depth).</p>`;
    els.forEach(e => {
      e.innerHTML = html;
      const tb = e.querySelector(".wk-t tbody"), n = tb ? tb.rows.length : 0;
      if (n > 8) {  // phones: first six metrics, then a button (CSS hides .wk-x rows only at phone widths)
        [...tb.rows].slice(6).forEach(r => r.classList.add("wk-x"));
        const b = document.createElement("button"); b.type = "button"; b.className = "wk-all"; b.textContent = `Show all ${n} metrics`;
        b.onclick = () => { e.classList.add("wk-open"); b.remove(); };
        e.querySelector(".tbl-wrap").after(b);
      }
    });
  }

  /* ---------- pool split: where every ZEC sits (any [data-pools] element) ---------- */
  const POOL_T = {
    en: { head: "Where all ZEC sits", tr: "Transparent", sh: "Shielded", lb: "Lockboxes", det: "Pool details", shp: "Shielded pools", aria: "Share of issued ZEC by pool",
      n: ["Public, like Bitcoin", "Shielded · the active pool", "Shielded · closed to deposits", "Shielded · spend-only", "Shielded · frozen", "Dev-fund lockboxes · not circulating"],
      f: (T, h) => `Of ${T} ZEC issued, at block ${h}. Live from a public Zebra node.` },
    es: { head: "Dónde está todo el ZEC", tr: "Transparente", sh: "Blindado", lb: "Lockboxes", det: "Detalle de pools", shp: "Pools blindados", aria: "Parte del ZEC emitido por pool",
      n: ["Público, como Bitcoin", "Blindado · el pool activo", "Blindado · cerrado a depósitos", "Blindado · solo retiros", "Blindado · congelado", "Lockboxes del fondo de desarrollo · fuera de circulación"],
      f: (T, h) => `De ${T} ZEC emitidos, en el bloque ${h}. En vivo desde un nodo Zebra público.` },
    pt: { head: "Onde está todo o ZEC", tr: "Transparente", sh: "Blindado", lb: "Lockboxes", det: "Detalhes dos pools", shp: "Pools blindados", aria: "Parcela do ZEC emitido por pool",
      n: ["Público, como o Bitcoin", "Blindado · o pool ativo", "Blindado · fechado a depósitos", "Blindado · apenas saques", "Blindado · congelado", "Lockboxes do fundo de desenvolvimento · fora de circulação"],
      f: (T, h) => `De ${T} ZEC emitidos, no bloco ${h}. Ao vivo de um nó Zebra público.` },
    tr: { head: "Tüm ZEC nerede", tr: "Şeffaf", sh: "Korumalı", lb: "Kilitli kasalar", det: "Havuz ayrıntıları", shp: "Korumalı havuzlar", aria: "Havuza göre çıkarılmış ZEC payı",
      n: ["Herkese açık, Bitcoin gibi", "Korumalı · aktif havuz", "Korumalı · yatırmaya kapalı", "Korumalı · yalnızca harcama", "Korumalı · dondurulmuş", "Geliştirme fonu kasaları · dolaşımda değil"],
      f: (T, h) => `Çıkarılmış ${T} ZEC'nin dağılımı, blok ${h}. Herkese açık bir Zebra düğümünden canlı.` },
    zh: { head: "全部 ZEC 在哪里", tr: "透明", sh: "屏蔽", lb: "锁仓", det: "资金池明细", shp: "屏蔽池", aria: "已发行 ZEC 按资金池的占比", n: ["公开，类似比特币", "屏蔽 · 活跃资金池", "屏蔽 · 已关闭存入", "屏蔽 · 仅可支出", "屏蔽 · 已冻结", "开发基金锁仓 · 不流通"], f: (T, h) => `已发行 ${T} ZEC，区块 ${h}。实时数据来自公共 Zebra 节点。` },
    ja: { head: "すべての ZEC の所在", tr: "透明", sh: "シールド", lb: "ロックボックス", det: "プールの内訳", shp: "シールドプール", aria: "プール別の発行済み ZEC の割合", n: ["公開、ビットコインと同様", "シールド · 現行プール", "シールド · 入金停止", "シールド · 出金のみ", "シールド · 凍結", "開発基金ロックボックス · 非流通"], f: (T, h) => `発行済み ${T} ZEC のうち、ブロック ${h} 時点。公開 Zebra ノードからのライブデータ。` },
    ko: { head: "모든 ZEC의 위치", tr: "투명", sh: "차폐", lb: "락박스", det: "풀 상세", shp: "차폐 풀", aria: "풀별 발행 ZEC 비중", n: ["공개, 비트코인과 같음", "차폐 · 활성 풀", "차폐 · 입금 중단", "차폐 · 출금 전용", "차폐 · 동결", "개발 기금 락박스 · 미유통"], f: (T, h) => `발행된 ${T} ZEC 기준, 블록 ${h}. 공개 Zebra 노드의 실시간 데이터.` },
    ru: { head: "Где находятся все ZEC", tr: "Прозрачные", sh: "Экранированные", lb: "Локбоксы", det: "Подробно по пулам", shp: "Экранированные пулы", aria: "Доля выпущенных ZEC по пулам", n: ["Публичный, как Bitcoin", "Экранированный · активный пул", "Экранированный · закрыт для пополнений", "Экранированный · только вывод", "Экранированный · заморожен", "Локбоксы фонда разработки · не в обращении"], f: (T, h) => `Из ${T} выпущенных ZEC, блок ${h}. Данные в реальном времени с публичного узла Zebra.` },
    de: { head: "Wo alle ZEC liegen", tr: "Transparent", sh: "Abgeschirmt", lb: "Lockboxen", det: "Pool-Details", shp: "Abgeschirmte Pools", aria: "Anteil der ausgegebenen ZEC nach Pool", n: ["Öffentlich, wie Bitcoin", "Abgeschirmt · der aktive Pool", "Abgeschirmt · für Einzahlungen geschlossen", "Abgeschirmt · nur Auszahlungen", "Abgeschirmt · eingefroren", "Lockboxen des Entwicklungsfonds · nicht im Umlauf"], f: (T, h) => `Von ${T} ausgegebenen ZEC, bei Block ${h}. Live von einem öffentlichen Zebra-Knoten.` },
    fr: { head: "Où se trouvent tous les ZEC", tr: "Transparent", sh: "Blindé", lb: "Lockboxes", det: "Détail des pools", shp: "Pools blindés", aria: "Part des ZEC émis par pool", n: ["Public, comme Bitcoin", "Blindé · le pool actif", "Blindé · fermé aux dépôts", "Blindé · retraits uniquement", "Blindé · gelé", "Lockboxes du fonds de développement · hors circulation"], f: (T, h) => `Sur ${T} ZEC émis, au bloc ${h}. En direct depuis un nœud Zebra public.` },
    sk: { head: "Kde sú všetky ZEC", tr: "Transparentné", sh: "Tienené", lb: "Lockboxy", det: "Podrobnosti o pooloch", shp: "Tienené pooly", aria: "Podiel vydaných ZEC podľa poolu", n: ["Verejné, ako Bitcoin", "Tienený · aktívny pool", "Tienený · zatvorený pre vklady", "Tienený · iba na míňanie", "Tienený · zmrazený", "Lockboxy rozvojového fondu · mimo obehu"], f: (T, h) => `Z ${T} vydaných ZEC, v bloku ${h}. Naživo z verejného uzla Zebra.` },
    cs: { head: "Kde jsou všechny ZEC", tr: "Transparentní", sh: "Stíněné", lb: "Lockboxy", det: "Podrobnosti o poolech", shp: "Stíněné pooly", aria: "Podíl vydaných ZEC podle poolu", n: ["Veřejné, jako Bitcoin", "Stíněný · aktivní pool", "Stíněný · uzavřený pro vklady", "Stíněný · jen k utrácení", "Stíněný · zmrazený", "Lockboxy rozvojového fondu · mimo oběh"], f: (T, h) => `Z ${T} vydaných ZEC, v bloku ${h}. Živě z veřejného uzlu Zebra.` },
  };
  function renderPools(L) {
    const els = $$("[data-pools]"); if (!els.length || !L.pools || !L.supply) return;
    const t = POOL_T[(document.documentElement.lang || "en").slice(0, 2)] || POOL_T.en;
    const P = L.pools, T = L.supply, pc = (v) => (v / T * 100), f2 = (v) => (v < 0.1 ? v.toFixed(2) : v.toFixed(1)) + "%";
    const sh = ["ironwood", "sapling", "orchard", "sprout"].reduce((a, k) => a + (P[k] || 0), 0);
    const segs = [
      [t.tr, P.transparent, "#c9c1bb", t.n[0]],
      ["Ironwood", P.ironwood, "#d39500", t.n[1]],
      ["Sapling", P.sapling, "#257de0", t.n[2]],
      ["Orchard", P.orchard, "#e0558f", t.n[3]],
      ["Sprout", P.sprout, "#6a4ce2", t.n[4]],
      [t.lb, (P.lockbox || 0) + (P.fdldf || 0), "#8f8580", t.n[5]],
    ];
    const bar = segs.map(s => `<i style="width:${pc(s[1] || 0)}%;background:${s[2]}" title="${s[0]}: ${f2(pc(s[1] || 0))}"></i>`).join("");
    const cell = (s) => `<div class="ps-c"><span class="ps-sw" style="background:${s[2]}"></span><div><span class="ps-h"><b>${s[0]}</b> <span class="ps-p">${f2(pc(s[1] || 0))}</span></span><span class="ps-z">${fmt.int(s[1])} ZEC</span><span class="ps-n">${s[3]}</span></div></div>`;
    const html = `<div class="ps-h"><span class="up-k">${t.head}</span><span class="ps-meta">${t.tr} <b>${f2(pc(P.transparent || 0))}</b> · ${t.sh} <b>${f2(pc(sh))}</b> · ${t.lb} <b>${f2(pc((P.lockbox || 0) + (P.fdldf || 0)))}</b></span><a class="textlink" href="tokenomics.html#pools">${t.det}</a></div>
      <div class="ps-bar" role="img" aria-label="${t.aria}">${bar}</div>
      <div class="ps-grid">${cell(segs[0])}<div class="ps-sh"><span class="ps-shl">${t.shp} · ${fmt.int(sh)} ZEC</span><div class="ps-shg">${segs.slice(1, 5).map(cell).join("")}</div></div>${cell(segs[5])}</div>
      <p class="ps-f">${t.f(fmt.int(T), fmt.int(L.height))}</p>`;
    const compact = html.slice(0, html.indexOf('<div class="ps-grid">')) + `<div class="ps-leg">${segs.filter(x => x[1]).map(x => `<span><i style="background:${x[2]}"></i>${x[0]} ${f2(pc(x[1]))}</span>`).join("")}</div>`;
    els.forEach(e => { e.innerHTML = e.dataset.pools === "compact" ? compact : html; });
  }

  /* ---------- tiny chart kit (SVG) ---------- */
  const NS = "http://www.w3.org/2000/svg";
  const el = (tag, attrs = {}, parent) => {
    const n = document.createElementNS(NS, tag);
    for (const k in attrs) n.setAttribute(k, attrs[k]);
    parent && parent.appendChild(n); return n;
  };
  function niceTicks(min, max, count = 5) {
    const span = max - min || 1, step0 = span / count, mag = Math.pow(10, Math.floor(Math.log10(step0)));
    const step = [1, 2, 2.5, 5, 10].map((m) => m * mag).find((s) => span / s <= count) || mag * 10;
    const out = []; for (let v = Math.floor(min / step) * step; v <= max + step * 0.001; v += step) out.push(+v.toFixed(10));
    return out;
  }
  function tipFor(box) {
    let t = box.querySelector(".tip"); if (!t) { t = document.createElement("div"); t.className = "tip"; box.appendChild(t); }
    return t;
  }
  function addTable(card, headers, rows) {
    let foot = card.querySelector(".chart-foot");
    if (!foot) { foot = document.createElement("div"); foot.className = "chart-foot"; card.appendChild(foot); }  // never drop a table silently
    let btn = foot.querySelector("button.tt");
    const wrap = document.createElement("div"); wrap.className = "chart-table tbl-wrap";
    wrap.innerHTML = `<table class="data"><thead><tr>${headers.map((h, i) => `<th class="${i ? "n" : ""}">${h}</th>`).join("")}</tr></thead><tbody>${rows
      .map((r) => `<tr>${r.map((c, i) => `<td class="${i ? "n" : ""}">${c}</td>`).join("")}</tr>`).join("")}</tbody></table>`;
    card.appendChild(wrap);
    if (!btn) { btn = document.createElement("button"); btn.className = "tt"; btn.type = "button"; btn.textContent = "Show data table"; foot.appendChild(btn); }
    btn.onclick = () => { const on = wrap.classList.toggle("on"); btn.textContent = on ? "Hide data table" : "Show data table"; };
  }

  /* Line/area chart. series: [{name,color,points:[[x(ms),y]]}]; opts: {yFmt, xFmt, area, height, refs:[{y,label}], logY, yMin} */
  function lineChart(box, series, opts = {}) {
    box.innerHTML = "";
    const W = box.clientWidth || 640, H = opts.height || 300, m = { t: 14, r: Math.min(opts.right ?? 64, W < 480 ? 50 : 1e9), b: 28, l: opts.left ?? 54 };
    const all = series.flatMap((s) => s.points);
    if (!all.length) { box.textContent = "No data."; return; }
    const xs = all.map((p) => p[0]), ys = all.map((p) => p[1]);
    const x0 = Math.min(...xs), x1 = Math.max(...xs);
    let y0 = opts.yMin ?? Math.min(0, ...ys), y1 = Math.max(...ys) * 1.06;
    // Ratios such as BTC per ZEC can lie entirely below 1.
    const log = opts.logY && Math.min(...ys) > 0;
    if (log) y0 = Math.max(opts.yMin ?? 0, Math.min(...ys) * 0.8);
    const ty = log ? (v) => Math.log10(v) : (v) => v;
    let ticks = niceTicks(y0, y1, 4);
    if (log) {
      if (y1 / y0 >= 10) {
        ticks = [];
        const multiples = y1 / y0 > 1000 ? [1] : [1, 2, 5];
        for (let e = Math.floor(ty(y0)); e <= Math.floor(ty(y1)); e++)
          for (const n of multiples) ticks.push(n * 10 ** e);
      }
      ticks = ticks.filter((v) => v >= y0 && v <= y1);
    }
    if (opts.left == null) { // widen the left margin for long axis labels so none is cut off on phones
      const len = Math.max(0, ...ticks.map((v) => String((opts.axisFmt || fmt.axis)(v)).length));
      m.l = Math.max(54, Math.round(len * 9.2 + 16));
    }
    const X = (v) => m.l + ((v - x0) / (x1 - x0 || 1)) * (W - m.l - m.r);
    const vis = (opts.marks || []).filter((mk) => mk.x >= x0 && mk.x <= x1).sort((a, b) => a.x - b.x);
    // On a dense timeline reserve a lane for each group of adjacent dates.
    // Keep the circles over the event dates, even at narrow phone widths.
    const lanes = [];
    const positions = opts.stackMarks && vis.map(mk => {
      const x = X(mk.x);
      let i = lanes.findIndex(last => x - last >= 20);
      if (i < 0) i = lanes.length;
      lanes[i] = x;
      return 14 + i * 20;
    });
    if (lanes.length) m.t = 10 + 20 * lanes.length;
    const Y = (v) => H - m.b - ((ty(v) - ty(y0)) / (ty(y1) - ty(y0) || 1)) * (H - m.t - m.b);
    const svg = el("svg", { width: W, height: H, viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": opts.label || "chart" }, box);
    const g = el("g", { class: "grid" }, svg), ax = el("g", { class: "axis" }, svg);
    ticks.forEach((v) => {
      el("line", { x1: m.l, x2: W - m.r, y1: Y(v), y2: Y(v) }, g);
      const t = el("text", { x: m.l - 10, y: Y(v) + 4, "text-anchor": "end" }, ax); t.textContent = (opts.axisFmt || fmt.axis)(v);
    });
    if (opts.left == null && !opts._fit) { // measured: if an axis label would be cut off, redraw with a wider left margin
      let wmax = 0; ax.querySelectorAll("text").forEach((t) => { try { wmax = Math.max(wmax, t.getComputedTextLength()); } catch (_) {} });
      if (wmax && wmax + 14 > m.l) return lineChart(box, series, Object.assign({}, opts, { left: Math.ceil(wmax + 16), _fit: true }));
    }
    const plotW = W - m.l - m.r, maxT = Math.max(2, Math.floor(plotW / 78)), spanD = (x1 - x0) / 864e5;
    let stepM = [1, 2, 3, 6, 12, 24, 48, 96].find((k) => spanD / 30.4 / k <= maxT + 0.25) || 96;
    const xt = opts.xTicks ? opts.xTicks(x0, x1) : (() => {
      const out = [];
      if (spanD < 45) { for (let i = 0; i <= Math.min(4, maxT); i++) out.push(x0 + ((x1 - x0) * i) / Math.min(4, maxT)); stepM = 0; return out; }
      const d0 = new Date(x0), d = new Date(Date.UTC(d0.getUTCFullYear(), d0.getUTCMonth() + 1, 1));
      while ((d.getUTCMonth() + (stepM >= 12 ? 0 : 0)) % Math.min(stepM, 12)) d.setUTCMonth(d.getUTCMonth() + 1);
      if (stepM >= 12) while (d.getUTCFullYear() % (stepM / 12)) d.setUTCFullYear(d.getUTCFullYear() + 1);
      for (; d.getTime() <= x1; d.setUTCMonth(d.getUTCMonth() + stepM)) out.push(d.getTime());
      return out;
    })();
    const xf = opts.xFmt || ((v) => { const d = new Date(v);
      if (!stepM) return d.toLocaleString("en-GB", { month: "short", day: "numeric", timeZone: "UTC" });
      if (stepM >= 12) return String(d.getUTCFullYear());
      return d.getUTCMonth() === 0 ? String(d.getUTCFullYear()) : d.toLocaleString("en-GB", { month: "short", timeZone: "UTC" }); });
    xt.forEach((v) => { const t = el("text", { x: X(v), y: H - 8, "text-anchor": "middle" }, ax); t.textContent = xf(v); });
    el("line", { x1: m.l, x2: W - m.r, y1: Y(y0), y2: Y(y0), stroke: "#cfc8c2" }, svg);
    (opts.refs || []).forEach((r) => {
      if (r.y < y0 || r.y > y1) return;
      el("line", { x1: m.l, x2: W - m.r, y1: Y(r.y), y2: Y(r.y), stroke: "#6b6667", "stroke-width": 1.5, "stroke-dasharray": "6 4" }, svg);
      const t = el("text", { x: m.l + 6, y: Y(r.y) - 6, class: "lbl-m" }, svg); t.textContent = r.label;
    });
    let lastBx = -99, row = 0;
    vis.forEach((mk, i) => {
      const bx = X(mk.x); row = bx - lastBx < 22 ? (row + 1) % 2 : 0; lastBx = bx;
      const by = positions ? positions[i] : m.t + 8 + row * 20;
      el("line", { x1: bx, x2: bx, y1: by + 8, y2: H - m.b, stroke: "#b8afa8", "stroke-width": 1, "stroke-dasharray": "2 3" }, svg);
      el("circle", { cx: bx, cy: by, r: 8.5, fill: "#271219", stroke: "#fff", "stroke-width": 1.5 }, svg);
      const t = el("text", { x: bx, y: by + 3.5, "text-anchor": "middle", fill: "#fff", "font-size": "10", "font-weight": "600", style: "font-family:var(--sans)" }, svg); t.textContent = i + 1;
      mk._n = i + 1;
    });
    if (opts.marksList) {
      opts.marksList.innerHTML = vis.length ? vis.map((mk) => `<li><span class="mk-n">${mk._n}</span><span class="mk-d">${fmt.date(mk.x)}</span><span class="mk-t">${mk.label}</span></li>`).join("") : "";
    }
    const ends = [];
    series.forEach((s) => {
      const d = s.points.map((p, i) => (i ? "L" : "M") + X(p[0]).toFixed(1) + "," + Y(p[1]).toFixed(1)).join("");
      if (opts.area) el("path", { d: d + `L${X(s.points.at(-1)[0])},${Y(y0)}L${X(s.points[0][0])},${Y(y0)}Z`, fill: s.color, "fill-opacity": 0.1 }, svg);
      el("path", { d, fill: "none", stroke: s.color, "stroke-width": 2, "stroke-linejoin": "round", "stroke-linecap": "round" }, svg);
      const last = s.points.at(-1);
      el("circle", { cx: X(last[0]), cy: Y(last[1]), r: 4, fill: s.color, stroke: "#fff", "stroke-width": 2 }, svg);
      if (opts.endLabels !== false && s.label !== false) ends.push({ x: X(last[0]) + 9, y: Y(last[1]) + 4, v: last[1] });
    });
    // end labels: push apart vertically so values never overlap (13px apart), keep inside the plot
    ends.sort((a, b) => a.y - b.y);
    for (let i = 1; i < ends.length; i++) if (ends[i].y - ends[i - 1].y < 13) ends[i].y = ends[i - 1].y + 13;
    for (let i = ends.length - 1; i >= 0; i--) { const lim = (i === ends.length - 1 ? H - m.b + 4 : ends[i + 1].y - 13); if (ends[i].y > lim) ends[i].y = lim; }
    ends.forEach((e) => { const t = el("text", { x: e.x, y: e.y, class: "lbl" }, svg); t.textContent = (opts.endFmt || opts.yFmt || fmt.compact)(e.v);
      // narrow screens: keep the label inside the chart (move it above the end point, right-aligned)
      let w = 0; try { w = t.getComputedTextLength(); } catch (_) {}
      if (w && e.x + w > W - 2) { t.setAttribute("text-anchor", "end"); t.setAttribute("x", W - 2); t.setAttribute("y", Math.max(12, e.y - 14)); } });
    // hover crosshair
    const cross = el("line", { y1: m.t, y2: H - m.b, stroke: "#271219", "stroke-width": 1, opacity: 0 }, svg);
    const dots = series.map((s) => el("circle", { r: 4, fill: s.color, stroke: "#fff", "stroke-width": 2, opacity: 0 }, svg));
    const hit = el("rect", { x: m.l, y: 0, width: W - m.l - m.r, height: H, fill: "transparent" }, svg);
    const tip = tipFor(box);
    const move = (ev) => {
      const r = svg.getBoundingClientRect(), px = (ev.touches ? ev.touches[0].clientX : ev.clientX) - r.left;
      const xv = x0 + ((px - m.l) / (W - m.l - m.r)) * (x1 - x0);
      let html = "", cx = null, cyMin = H;
      series.forEach((s, i) => {
        let best = s.points[0]; for (const p of s.points) if (Math.abs(p[0] - xv) < Math.abs(best[0] - xv)) best = p;
        cx = X(best[0]); const cy = Y(best[1]); cyMin = Math.min(cyMin, cy);
        dots[i].setAttribute("cx", cx); dots[i].setAttribute("cy", cy); dots[i].setAttribute("opacity", 1);
        if (!i) html += `<b>${(opts.tipX || fmt.date)(best[0])}</b><br>`;
        html += `${series.length > 1 ? `<span style="display:inline-block;width:8px;height:8px;border-radius:2px;background:${s.color};margin-right:6px"></span>${s.name}: ` : ""}${(opts.tipY || opts.yFmt || fmt.compact)(best[1])}<br>`;
      });
      const near = vis.find((mk) => Math.abs(X(mk.x) - px) < 10);
      if (near) html += `<span style="display:block;margin-top:4px;padding-top:4px;border-top:1px solid rgba(255,255,255,.25)">${near._n}. ${near.label}</span>`;
      cross.setAttribute("x1", cx); cross.setAttribute("x2", cx); cross.setAttribute("opacity", 0.35);
      tip.innerHTML = html.replace(/<br>$/, ""); tip.style.left = Math.min(Math.max(cx, 80), W - 80) + "px"; tip.style.top = cyMin + "px"; tip.classList.add("on");
    };
    const leave = () => { tip.classList.remove("on"); cross.setAttribute("opacity", 0); dots.forEach((d) => d.setAttribute("opacity", 0)); };
    hit.addEventListener("mousemove", move); hit.addEventListener("touchmove", move, { passive: true });
    hit.addEventListener("mouseleave", leave); hit.addEventListener("touchend", leave);
  }

  /* Vertical bars. data: [{label, value, color?, note?}] */
  function barChart(box, data, opts = {}) {
    box.innerHTML = "";
    const W = box.clientWidth || 640, H = opts.height || 260, m = { t: 22, r: 10, b: 30, l: opts.left ?? 50 };
    const max = Math.max(...data.map((d) => d.value)) * 1.08;
    const svg = el("svg", { width: W, height: H, viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": opts.label || "bar chart" }, box);
    const g = el("g", { class: "grid" }, svg), ax = el("g", { class: "axis" }, svg);
    const Y = (v) => H - m.b - (v / max) * (H - m.t - m.b);
    niceTicks(0, max, 4).forEach((v) => { if (v > max) return; el("line", { x1: m.l, x2: W - m.r, y1: Y(v), y2: Y(v) }, g); const t = el("text", { x: m.l - 10, y: Y(v) + 4, "text-anchor": "end" }, ax); t.textContent = (opts.axisFmt || fmt.axis)(v); });
    const band = (W - m.l - m.r) / data.length, bw = Math.min(24, band * 0.6), tip = tipFor(box);
    data.forEach((d, i) => {
      const cx = m.l + band * i + band / 2, y = Y(d.value), h = H - m.b - y, r = Math.min(4, h);
      const p = `M${cx - bw / 2},${H - m.b}V${y + r}Q${cx - bw / 2},${y} ${cx - bw / 2 + r},${y}H${cx + bw / 2 - r}Q${cx + bw / 2},${y} ${cx + bw / 2},${y + r}V${H - m.b}Z`;
      el("path", { d: p, fill: d.color || "var(--s1)" }, svg);
      if (opts.labelEvery == null || i % opts.labelEvery === 0 || (i === data.length - 1 && i % opts.labelEvery > opts.labelEvery / 2)) { const t = el("text", { x: cx, y: H - 10, "text-anchor": "middle" }, ax); t.textContent = d.label; }
      if (d.showValue) { const t = el("text", { x: cx, y: y - 7, "text-anchor": "middle", class: "lbl" }, svg); t.textContent = (opts.valFmt || opts.yFmt || fmt.compact)(d.value); }
      const hitr = el("rect", { x: m.l + band * i, y: m.t, width: band, height: H - m.t - m.b, fill: "transparent" }, svg);
      hitr.addEventListener("mouseenter", () => { tip.innerHTML = `<b>${d.label}</b><br>${(opts.tipFmt || opts.valFmt || opts.yFmt || fmt.compact)(d.value)}${d.note ? "<br>" + d.note : ""}`; tip.style.left = cx + "px"; tip.style.top = y + "px"; tip.classList.add("on"); });
      hitr.addEventListener("mouseleave", () => tip.classList.remove("on"));
    });
    el("line", { x1: m.l, x2: W - m.r, y1: H - m.b, y2: H - m.b, stroke: "#cfc8c2" }, svg);
  }

  /* Tall segmented bar (one whole split into parts). parts: [{name,value,color,dark?}] */
  /* pick dark or white label text by WCAG contrast against the segment colour */
  function inkBetter(hex) {
    const m = /^#([0-9a-f]{6})$/i.exec(hex || ""); if (!m) return false;
    const L = (h) => [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16) / 255).map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)).reduce((a, v, i) => a + v * [0.2126, 0.7152, 0.0722][i], 0);
    const l = L(m[1]), ink = L("120d0f");
    return (l + 0.05) / (ink + 0.05) > 1.05 / (l + 0.05);
  }
  function segBar(box, parts, opts = {}) {
    const total = parts.reduce((a, p) => a + p.value, 0);
    box.innerHTML = "";
    const leg = document.createElement("div"); leg.className = "legend";
    leg.innerHTML = parts.map((p) => `<span><i style="background:${p.color}"></i>${p.name}</span>`).join("");
    const bar = document.createElement("div"); bar.className = "segbar"; bar.setAttribute("role", "img");
    bar.setAttribute("aria-label", parts.map((p) => `${p.name} ${((p.value / total) * 100).toFixed(1)}%`).join(", "));
    const tip = tipFor(box);
    parts.forEach((p) => {
      if (!p.value) return;
      const s = document.createElement("div"), share = (p.value / total) * 100;
      s.style.flex = `${p.value} 1 0`; s.style.background = p.color; if (p.dark || inkBetter(p.color)) s.classList.add("dk");
      s.tabIndex = 0; s.textContent = share >= 7 ? share.toFixed(share >= 10 ? 0 : 1) + "%" : "";
      const show = () => { tip.innerHTML = `<b>${p.name}</b><br>${(opts.fmt || fmt.zec)(p.value)} · ${share.toFixed(2)}%`; tip.style.left = s.offsetLeft + s.offsetWidth / 2 + "px"; tip.style.top = s.offsetTop + "px"; tip.classList.add("on"); };
      s.addEventListener("mouseenter", show); s.addEventListener("focus", show);
      s.addEventListener("mouseleave", () => tip.classList.remove("on")); s.addEventListener("blur", () => tip.classList.remove("on"));
      bar.appendChild(s);
    });
    box.appendChild(leg); box.appendChild(bar);
    requestAnimationFrame(() => bar.querySelectorAll("div").forEach((s) => { if (s.scrollWidth > s.clientWidth + 1) s.textContent = ""; })); // label too wide for its segment (phones)
  }


  /* Stacked area. xs: [ms], groups: [{name, color, vals:[number per x]}] (bottom first); opts: {height, axisFmt, tipFmt, label, marks:[{x,label}], marksList, totalName} */
  function stackChart(box, xs, groups, opts = {}) {
    box.innerHTML = "";
    if (!xs.length) { box.textContent = "No data."; return; }
    const W = box.clientWidth || 640, H = opts.height || 320, m = { t: 14, r: W < 480 ? 50 : 70, b: 28, l: 58 };
    const tot = xs.map((_, i) => groups.reduce((a, g) => a + (g.vals[i] || 0), 0)), hi = Math.max(...tot) * 1.06;
    const af = opts.axisFmt || fmt.axis, tf = opts.tipFmt || fmt.compact;
    const tk = niceTicks(0, hi, 4); const lw = Math.max(...tk.map((v) => String(af(v)).length)); m.l = Math.max(54, Math.round(lw * 9.2 + 16));
    const x0 = xs[0], x1 = xs[xs.length - 1], X = (v) => m.l + ((v - x0) / (x1 - x0 || 1)) * (W - m.l - m.r), Y = (v) => H - m.b - (v / hi) * (H - m.t - m.b);
    const vis = (opts.marks || []).filter((mk) => mk.x >= x0 && mk.x <= x1).sort((a, b) => a.x - b.x);
    if (vis.length) m.t = 30;
    const svg = el("svg", { width: W, height: H, viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": opts.label || "stacked chart" }, box);
    const g = el("g", { class: "grid" }, svg), ax = el("g", { class: "axis" }, svg);
    tk.forEach((v) => { if (v > hi) return; el("line", { x1: m.l, x2: W - m.r, y1: Y(v), y2: Y(v) }, g); const t = el("text", { x: m.l - 10, y: Y(v) + 4, "text-anchor": "end" }, ax); t.textContent = af(v); });
    const plotW = W - m.l - m.r, spanY = (x1 - x0) / 31557600000, step = [1, 2, 3, 4, 5, 10].find((k) => spanY / k <= Math.max(2, Math.floor(plotW / 60))) || 10;
    for (let y = new Date(x0).getUTCFullYear() + 1; Date.UTC(y, 0, 1) <= x1; y++) if (y % step === 0) { const t = el("text", { x: X(Date.UTC(y, 0, 1)), y: H - 8, "text-anchor": "middle" }, ax); t.textContent = y; }
    const base = xs.map(() => 0);
    groups.forEach((gr) => {
      const top = base.map((b, i) => b + (gr.vals[i] || 0));
      if (top.some((v, i) => v > base[i])) {
        const d = "M" + top.map((v, i) => X(xs[i]).toFixed(1) + "," + Y(v).toFixed(1)).join("L") + "L" + base.map((v, i) => X(xs[i]).toFixed(1) + "," + Y(v).toFixed(1)).reverse().join("L") + "Z";
        el("path", { d, fill: gr.color, "fill-opacity": 0.9, stroke: "#fff", "stroke-width": 0.5 }, svg);
      }
      top.forEach((v, i) => (base[i] = v));
    });
    el("path", { d: "M" + tot.map((v, i) => X(xs[i]).toFixed(1) + "," + Y(v).toFixed(1)).join("L"), fill: "none", stroke: "#271219", "stroke-width": 1.5 }, svg);
    el("line", { x1: m.l, x2: W - m.r, y1: Y(0), y2: Y(0), stroke: "#cfc8c2" }, svg);
    const et = el("text", { x: X(x1) + 6, y: Y(tot[tot.length - 1]) + 4, class: "lbl" }, svg); et.textContent = af(tot[tot.length - 1]);
    let ew = 0; try { ew = et.getComputedTextLength(); } catch (_) {}
    if (ew && X(x1) + 6 + ew > W - 2) { et.setAttribute("text-anchor", "end"); et.setAttribute("x", W - 2); et.setAttribute("y", Y(tot[tot.length - 1]) - 8); }
    let lastBx = -99, row = 0;
    vis.forEach((mk, i) => {
      const bx = X(mk.x); row = bx - lastBx < 22 ? (row + 1) % 2 : 0; lastBx = bx; const by = 12 + row * 0;
      el("line", { x1: bx, x2: bx, y1: by + 8, y2: H - m.b, stroke: "#271219", "stroke-width": 1, "stroke-dasharray": "2 3", opacity: 0.5 }, svg);
      el("circle", { cx: bx, cy: by, r: 8.5, fill: "#271219", stroke: "#fff", "stroke-width": 1.5 }, svg);
      const t = el("text", { x: bx, y: by + 3.5, "text-anchor": "middle", fill: "#fff", "font-size": "10", "font-weight": "600", style: "font-family:var(--sans)" }, svg); t.textContent = i + 1; mk._n = i + 1;
    });
    if (opts.marksList) opts.marksList.innerHTML = vis.map((mk) => `<li><span class="mk-n">${mk._n}</span><span class="mk-d">${fmt.date(mk.x)}</span><span class="mk-t">${mk.label}</span></li>`).join("");
    const cross = el("line", { y1: m.t, y2: H - m.b, stroke: "#271219", "stroke-width": 1, opacity: 0 }, svg);
    const hit = el("rect", { x: m.l, y: 0, width: plotW, height: H, fill: "transparent" }, svg), tip = tipFor(box);
    const move = (ev) => {
      const r = svg.getBoundingClientRect(), px = (ev.touches ? ev.touches[0].clientX : ev.clientX) - r.left, xv = x0 + ((px - m.l) / plotW) * (x1 - x0);
      let i = 0; for (let k = 0; k < xs.length; k++) if (Math.abs(xs[k] - xv) < Math.abs(xs[i] - xv)) i = k;
      cross.setAttribute("x1", X(xs[i])); cross.setAttribute("x2", X(xs[i])); cross.setAttribute("opacity", 0.35);
      tip.innerHTML = `<b>${fmt.date(xs[i])}</b><br>` + groups.slice().reverse().filter((gr) => gr.vals[i]).map((gr) => `<span style="display:inline-block;width:8px;height:8px;border-radius:2px;background:${gr.color};margin-right:6px"></span>${gr.name}: ${tf(gr.vals[i])}`).join("<br>") + `<br><b>${opts.totalName || "Total"}: ${tf(tot[i])}</b>`;
      tip.style.left = Math.min(Math.max(X(xs[i]), 90), W - 90) + "px"; tip.style.top = Y(tot[i]) + "px"; tip.classList.add("on");
    };
    const leave = () => { tip.classList.remove("on"); cross.setAttribute("opacity", 0); };
    hit.addEventListener("mousemove", move); hit.addEventListener("touchmove", move, { passive: true }); hit.addEventListener("mouseleave", leave); hit.addEventListener("touchend", leave);
  }

  window.ZCHART = { lineChart, barChart, segBar, stackChart, addTable, niceTicks };

  /* ---------- in-page subnav highlight ---------- */
  const sub = $(".subnav");
  if (sub && "IntersectionObserver" in window) {
    const links = $$("a", sub), map = new Map(links.map((a) => [a.getAttribute("href").slice(1), a]));
    const io = new IntersectionObserver((ents) => ents.forEach((e) => { if (e.isIntersecting) { links.forEach((l) => l.classList.remove("on")); map.get(e.target.id)?.classList.add("on"); } }), { rootMargin: "-40% 0px -55% 0px" });
    map.forEach((_, id) => { const t = document.getElementById(id); t && io.observe(t); });
  }

  /* ---------- relative "updated" stamps ---------- */
  $$("time[data-rel]").forEach((t) => {
    const d = new Date(t.getAttribute("datetime")), days = Math.round((Date.now() - d) / 864e5);
    t.title = d.toISOString().slice(0, 10);
    t.textContent = days <= 0 ? "today" : days === 1 ? "yesterday" : days < 60 ? days + " days ago" : fmt.date(d);
  });
})();

/* Tabsets: <div class="tabset"> with children [data-tab="Label"]. Deep links to an id inside a panel open it. */
document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".tabset").forEach((ts, n) => {
    const panels = [...ts.children].filter((c) => c.hasAttribute("data-tab"));
    if (panels.length < 2) return;
    const bar = document.createElement("div");
    bar.className = "tabbar"; bar.setAttribute("role", "tablist");
    if (ts.dataset.label) bar.setAttribute("aria-label", ts.dataset.label);
    const btns = panels.map((p, i) => {
      if (!p.id) p.id = "tabp" + n + "-" + i;
      const b = document.createElement("button");
      b.type = "button"; b.textContent = p.dataset.tab; b.id = p.id + "-t";
      b.setAttribute("role", "tab"); b.setAttribute("aria-controls", p.id);
      p.setAttribute("role", "tabpanel"); p.setAttribute("aria-labelledby", b.id);
      b.addEventListener("click", () => { show(i); if (history.replaceState) history.replaceState(null, "", location.pathname + location.search + "#" + p.id); });
      b.addEventListener("keydown", (e) => { const d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0; if (d) { const j = (i + d + panels.length) % panels.length; show(j); btns[j].focus(); } });
      bar.appendChild(b); return b;
    });
    const show = (k) => panels.forEach((p, i) => {
      const on = i === k; p.classList.toggle("tab-off", !on); p.setAttribute("aria-hidden", on ? "false" : "true");
      btns[i].setAttribute("aria-selected", on ? "true" : "false"); btns[i].tabIndex = on ? 0 : -1;
      if (on) window.dispatchEvent(new Event("resize"));
    });
    ts.insertBefore(bar, panels[0]);
    const open = () => { const h = decodeURIComponent(location.hash.slice(1)); const k = h ? panels.findIndex((p) => p.id === h || p.querySelector("#" + CSS.escape(h))) : -1; return k; };
    const k0 = open(); show(k0 >= 0 ? k0 : 0);
    if (k0 >= 0) { const t = document.getElementById(decodeURIComponent(location.hash.slice(1))); if (t) requestAnimationFrame(() => t.scrollIntoView({ block: "start" })); }
    window.addEventListener("hashchange", () => { const k = open(); if (k >= 0) { show(k); const t = document.getElementById(decodeURIComponent(location.hash.slice(1))); if (t) requestAnimationFrame(() => t.scrollIntoView({ block: "start" })); } });
  });
});

/* Printing: open folded details (risk cards, FAQ) so paper copies are complete; links into folded text open it */
window.addEventListener("beforeprint", () => document.querySelectorAll("details:not([open])").forEach((d) => { d.dataset.pr = "1"; d.open = true; }));
window.addEventListener("afterprint", () => document.querySelectorAll("details[data-pr]").forEach((d) => { d.open = false; delete d.dataset.pr; }));
document.addEventListener("DOMContentLoaded", () => {
  const openTo = () => { const h = decodeURIComponent(location.hash.slice(1)); const t = h && document.getElementById(h); const d = t && t.closest("details"); if (d && !d.open) { d.open = true; t.scrollIntoView({ block: "start" }); } };
  openTo(); window.addEventListener("hashchange", openTo);
});

/* Phones: text-heavy tables (any cell over 70 characters) become one labelled card per row */
document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("table.data").forEach((t) => {
    if (t.closest(".chart-card") || t.classList.contains("wk") || t.classList.contains("cx")) return;
    const heads = [...t.querySelectorAll("thead th")].map((th) => th.textContent.trim());
    if (heads.length < (t.hasAttribute("data-stack") ? 2 : 3)) return;
    const rows = [...t.querySelectorAll("tbody tr")];
    if (!rows.some((r) => [...r.cells].some((c) => c.textContent.trim().length > 70))) return;
    t.classList.add("stack");
    rows.forEach((r) => [...r.cells].forEach((c, i) => { if (heads[i] && !c.hasAttribute("data-l")) c.setAttribute("data-l", heads[i]); if (i === 0 || c.textContent.trim().length > 28) c.classList.add("w"); }));
  });
});

/* Phones: long tables marked .fold show their first 5 rows, with a button for the rest */
const zFold = () => {
  document.querySelectorAll("table.fold:not(.open)").forEach((t) => {
    const n = t.querySelectorAll("tbody tr").length;
    if (n <= 6 || t.parentElement.querySelector(".fold-btn")) return;
    const b = document.createElement("button");
    t.classList.add("folded"); b.type = "button"; b.className = "fold-btn"; b.textContent = (t.classList.contains("fold-end") ? "Show all " + n + ", including earlier ones" : "Show all " + n);
    b.addEventListener("click", () => { t.classList.add("open"); b.remove(); });
    t.classList.contains("fold-end") ? t.insertAdjacentElement("beforebegin", b) : t.insertAdjacentElement("afterend", b);
  });
};
window.addEventListener("load", () => { zFold(); setTimeout(zFold, 3000); });

/* Risk factors: an at-a-glance map of every risk, grouped by our severity label, linking to its card */
document.addEventListener("DOMContentLoaded", () => {
  const nav = document.getElementById("riskmap"); if (!nav) return;
  const groups = {};
  document.querySelectorAll(".risk[id]").forEach((r) => { const hh = r.querySelector("h2, h3"); if (!hh) return;
    const sev = (r.querySelector(".row .tag") || {}).textContent || "Other";
    const cat = (r.querySelectorAll(".row .tag")[1] || {}).textContent || "";
    (groups[sev.trim()] = groups[sev.trim()] || []).push(`<a href="#${r.id}"><b>${hh.textContent}</b><span>${cat}</span></a>`);
  });
  nav.innerHTML = ["High", "Medium", "Low"].filter((k) => groups[k]).map((k) =>
    `<div class="rm-g rm-${k.toLowerCase()}"><span class="rm-k">${k} · ${groups[k].length}</span><div class="rm-l">${groups[k].join("")}</div></div>`).join("");
});

/* Section headings: a "#" link that copies the section's address, for sharing */
document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("main section[id] .sec-head h2, .fg-text section[id] > .eyebrow").forEach((h) => {
    const id = h.closest("section").id; if (!id || (h.nextElementSibling && h.nextElementSibling.classList.contains("h-anchor"))) return;
    const a = document.createElement("a");
    a.className = "h-anchor"; a.href = "#" + id; a.textContent = "Copy link";
    a.setAttribute("aria-label", "Copy link to this section");
    a.addEventListener("click", (e) => {
      const url = location.origin + location.pathname + "#" + id;
      if (navigator.clipboard) { e.preventDefault(); navigator.clipboard.writeText(url).then(() => { a.textContent = "Link copied"; a.classList.add("ok"); setTimeout(() => { a.textContent = "Copy link"; a.classList.remove("ok"); }, 1600); }); history.replaceState && history.replaceState(null, "", "#" + id); }
    });
    h.insertAdjacentElement("afterend", a);
  });
});

/* Phones: tables marked data-clamp cut each row's long text to three lines, with a "Read more" button */
document.addEventListener("DOMContentLoaded", () => {
  if (!matchMedia("(max-width: 600px)").matches) return;
  document.querySelectorAll("table[data-clamp] tbody tr").forEach((r) => {
    const c = r.cells[r.cells.length - 1];
    if (!c || c.textContent.trim().length < 160 || c.querySelector(".clp")) return;
    const s = document.createElement("span"); s.className = "clp";
    while (c.firstChild) s.appendChild(c.firstChild);
    c.appendChild(s);
    const b = document.createElement("button"); b.type = "button"; b.className = "clp-btn"; b.textContent = "Read more"; b.setAttribute("aria-expanded", "false");
    b.addEventListener("click", () => { const o = c.classList.toggle("clp-open"); b.textContent = o ? "Show less" : "Read more"; b.setAttribute("aria-expanded", String(o)); });
    c.appendChild(b);
  });
});

/* Phones: long section intros (.sec-head > p) show three lines, with "Read more" (not on the home page) */
document.addEventListener("DOMContentLoaded", () => {
  if (!matchMedia("(max-width: 600px)").matches || /(^|\/)(index\.html)?$/.test(location.pathname)) return;
  document.querySelectorAll(".sec-head > p").forEach((p) => {
    if (p.textContent.trim().length < 240 || p.querySelector(".clp")) return;
    const s = document.createElement("span"); s.className = "clp";
    while (p.firstChild) s.appendChild(p.firstChild);
    p.appendChild(s);
    const b = document.createElement("button"); b.type = "button"; b.className = "clp-btn"; b.textContent = "Read more"; b.setAttribute("aria-expanded", "false");
    b.addEventListener("click", () => { const o = p.classList.toggle("clp-open"); b.textContent = o ? "Show less" : "Read more"; b.setAttribute("aria-expanded", String(o)); });
    p.appendChild(b);
  });
});

/* Deep links: charts above the target load late and push it down, so re-anchor a few times unless the reader has started scrolling */
(() => {
  if (!location.hash || location.hash.length < 2) return;
  let moved = false; const stop = () => { moved = true; };
  ["wheel", "touchstart", "keydown", "mousedown"].forEach((e) => window.addEventListener(e, stop, { passive: true, once: true }));
  const fix = () => { if (moved) return; let t = null; try { t = document.getElementById(decodeURIComponent(location.hash.slice(1))); } catch (e) {} if (t && t.offsetParent !== null && Math.abs(t.getBoundingClientRect().top) > 200) t.scrollIntoView({ block: "start", behavior: "instant" }); };
  let timer = 0; const ro = window.ResizeObserver ? new ResizeObserver(() => { clearTimeout(timer); timer = setTimeout(fix, 120); }) : null;
  document.addEventListener("DOMContentLoaded", () => { if (ro) { ro.observe(document.documentElement); const m = document.querySelector("main"); if (m) ro.observe(m); } setTimeout(() => ro && ro.disconnect(), 10000); });
  window.addEventListener("load", () => [300, 1500].forEach((ms) => setTimeout(fix, ms)));
})();
