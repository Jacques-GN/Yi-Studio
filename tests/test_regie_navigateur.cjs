/* Tests navigateur réels de la régie, sans nouvelle dépendance : node:test + le Playwright déjà présent dans
   yi-runtime. Lancer depuis la racine : node --test tests/test_regie_navigateur.cjs */
const assert = require("node:assert/strict");
const { spawn } = require("node:child_process");
const { once } = require("node:events");
const os = require("node:os");
const path = require("node:path");
const { createRequire } = require("node:module");
const test = require("node:test");

const racine = path.resolve(__dirname, "..");
const runtime = process.env.YI_RUNTIME || path.join(os.homedir(), ".local", "share", "yi-runtime");
const { chromium } = createRequire(path.join(runtime, "package.json"))("playwright");

async function demarrerServeur() {
  const enfant = spawn(process.env.PYTHON || "python", ["tests/serveur_regie_essai.py"], {
    cwd: racine, env: { ...process.env, PYTHONUTF8: "1" }, stdio: ["pipe", "pipe", "pipe"],
  });
  let tampon = "";
  const url = await new Promise((resolve, reject) => {
    const minuteur = setTimeout(() => reject(new Error("serveur de test trop long à démarrer")), 20000);
    enfant.stdout.on("data", morceau => {
      tampon += morceau.toString();
      const trouve = tampon.match(/http:\/\/127\.0\.0\.1:\d+\//);
      if (trouve) { clearTimeout(minuteur); resolve(trouve[0]); }
    });
    enfant.stderr.on("data", morceau => { tampon += morceau.toString(); });
    enfant.once("exit", code => { clearTimeout(minuteur); reject(new Error(`serveur arrêté (${code}) : ${tampon}`)); });
  });
  return { enfant, url };
}

test("la régie est fonctionnelle dans Chromium", { timeout: 90000 }, async (t) => {
  const { enfant, url } = await demarrerServeur();
  const navigateur = await chromium.launch({ headless: true });
  const erreurs = [];
  try {
    const contexte = await navigateur.newContext({ viewport: { width: 1440, height: 900 } });
    const page = await contexte.newPage();
    page.on("pageerror", erreur => erreurs.push(erreur.message));
    await page.goto(url, { waitUntil: "networkidle" });
    await page.waitForFunction(() => document.querySelectorAll("#pisteSousTitre button").length === 1);

    await t.test("chargement hors ligne et vraies pistes", async () => {
      assert.equal(await page.locator("#pisteSousTitre button").count(), 1);
      assert.equal(await page.locator("#pisteMotion > div").count(), 1);
      assert.equal(await page.locator("#clipsSection").count(), 0);
      assert.equal(await page.evaluate(() => document.querySelector("#videoContainer").style.aspectRatio), "360 / 640");
    });

    await t.test("le suivi du transcript ne déplace pas la page", async () => {
      await page.setViewportSize({ width: 390, height: 844 });
      const avant = await page.evaluate(() => window.scrollY);
      await page.evaluate(() => document.getElementById("video").play());
      await page.waitForTimeout(2200);
      await page.evaluate(() => document.getElementById("video").pause());
      const apres = await page.evaluate(() => window.scrollY);
      assert.equal(apres, avant);
      assert.ok(await page.evaluate(() => document.getElementById("transcriptContainer").scrollTop > 0));
      await page.evaluate(() => { document.getElementById("video").currentTime = 0; window.scrollTo(0, 0); });
      await page.setViewportSize({ width: 1440, height: 900 });
    });

    await t.test("l'aide Feedback est en français et cliquable", async () => {
      assert.ok((await page.locator("#emptyFeedbackState").textContent()).includes("Aucun retour sur cette version"));
      await page.locator("#emptyFeedbackState button", { hasText: "Comment" }).click();
      assert.equal(await page.evaluate(() => document.activeElement.id), "feedbackInput");
      await page.locator("#emptyFeedbackState button", { hasText: "Cut" }).click();
      assert.ok((await page.locator("#modeHelp").textContent()).includes("Maj+clic"));
      await page.locator("#emptyFeedbackState button", { hasText: "Sous-titre" }).click();
      assert.equal(await page.locator("#feedbackInput").inputValue(), "Bonjour à tous les experts");
    });

    await t.test("onde réelle : le sinus dépasse le silence", async () => {
      const reponse = await contexte.request.get(`${url}api/onde`);
      assert.equal(reponse.status(), 200);
      const onde = await reponse.json();
      const milieu = Math.floor(onde.niveaux.length / 2);
      const moyenne = valeurs => valeurs.reduce((a, b) => a + b, 0) / valeurs.length;
      assert.ok(moyenne(onde.niveaux.slice(0, milieu)) > moyenne(onde.niveaux.slice(milieu)) * 5);
    });

    await t.test("correction manuelle d'un sous-titre", async () => {
      await page.locator("#pisteSousTitre button").click();
      assert.equal(await page.locator("#feedbackInput").inputValue(), "Bonjour à tous les experts");
      await page.locator("#feedbackInput").fill("Bonjour corrigé");
      await page.locator("#feedbackSubmitBtn").click();
      await page.waitForFunction(() => document.querySelector("#feedbackItemsList").textContent.includes("Bonjour corrigé"));
      const type = await page.evaluate(() => JSON.parse(localStorage.getItem("yi-revue-monter-v1-revue")).retours[0].type);
      assert.equal(type, "sous_titre");
    });

    await t.test("dessin souris normalisé et persisté", async () => {
      await page.locator("#drawToolBtn").click();
      const boite = await page.locator("#drawCanvas").boundingBox();
      await page.mouse.move(boite.x + boite.width * 0.2, boite.y + boite.height * 0.3);
      await page.mouse.down();
      await page.mouse.move(boite.x + boite.width * 0.7, boite.y + boite.height * 0.6, { steps: 8 });
      await page.mouse.up();
      await page.getByRole("button", { name: "Ajouter le dessin" }).click();
      await page.waitForFunction(() => document.querySelector("#feedbackItemsList").textContent.includes("DRAW"));
      const dessin = await page.evaluate(() => JSON.parse(localStorage.getItem("yi-revue-monter-v1-revue")).retours[0]);
      assert.equal(dessin.type, "dessin");
      assert.ok(dessin.traits[0].every(([x, y]) => x >= 0 && x <= 1 && y >= 0 && y <= 1));
      assert.ok(dessin.zone.x0 <= dessin.zone.x1 && dessin.zone.y0 <= dessin.zone.y1);
    });

    await t.test("Options produit un retour ciblé", async () => {
      await page.locator("#optionsTab").click();
      await page.locator("#optionTarget").fill("e2");
      await page.locator("#optionKind").selectOption("animation");
      await page.locator("#optionAction").selectOption("glisse");
      await page.locator("#optionValue").fill("1,2");
      await page.locator("#optionAddBtn").click();
      await page.waitForFunction(() => document.querySelector("#feedbackItemsList").textContent.includes("[animation] e2 : glisse — 1,2"));
    });

    await t.test("glisser-déposer PNG joint au retour", async () => {
      const png = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=";
      await page.evaluate(base64 => {
        const octets = Uint8Array.from(atob(base64), c => c.charCodeAt(0));
        const transfert = new DataTransfer();
        transfert.items.add(new File([octets], "reference.png", { type: "image/png" }));
        document.dispatchEvent(new DragEvent("drop", { dataTransfer: transfert, bubbles: true, cancelable: true }));
      }, png);
      await page.waitForFunction(() => document.querySelector("#feedbackItemsList img") !== null);
      const src = await page.locator("#feedbackItemsList img").first().getAttribute("src");
      const media = await contexte.request.get(`${url.replace(/\/$/, "")}${src}`);
      assert.equal(media.status(), 200);
    });

    await t.test("zoom et responsive", async () => {
      await page.getByTitle("Zoomer", { exact: true }).click();
      assert.equal(await page.locator("#zoomLevelText").textContent(), "1.2×");
      for (const [width, height] of [[390, 844], [820, 1180], [1440, 900]]) {
        await page.setViewportSize({ width, height });
        assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `débordement à ${width}`);
      }
    });

    await t.test("double confirmation et notification de réception", async () => {
      await page.locator("#reviseBtn").click();
      assert.equal(await page.locator("#confirmOverlay").isVisible(), true);
      await page.locator("#confirmCancelBtn").click();
      assert.equal(await page.locator("#confirmOverlay").isVisible(), false);
      assert.equal(await page.locator("#reviseBtn").isDisabled(), false);

      await page.locator("#reviseBtn").click();
      await page.locator("#confirmSendBtn").click();
      await page.waitForFunction(() => document.querySelector("#sendNotice").classList.contains("flex"));
      assert.ok((await page.locator("#sendNoticeText").textContent()).includes("bien reçues"));
      assert.equal(await page.locator("#validateBtn").isDisabled(), true);
      assert.equal(await page.locator("#reviseBtn").isDisabled(), true);
    });

    assert.deepEqual(erreurs, []);
  } finally {
    await navigateur.close();
    enfant.stdin.end("\n");
    const sortie = once(enfant, "exit");
    const minuteur = setTimeout(() => enfant.kill(), 5000);
    await sortie;
    clearTimeout(minuteur);
  }
});
