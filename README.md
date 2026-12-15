# Запуск (безкоштовно)
1. github.com: створіть акаунт і порожній репозиторій `ai-clock`.
2. Add file → Upload files: перетягніть УВЕСЬ вміст цієї папки, разом із `.github`
   (приховану папку увімкніть: Ctrl+H у Linux, Cmd+Shift+. на Mac, "Приховані елементи" у Windows).
3. Settings → Actions → General → Workflow permissions → Read and write permissions → Save.
4. Actions → news-agent → Run workflow. Далі агент запускається кожні 6 годин.
5. dash.cloudflare.com → Workers & Pages → Create → Pages → Connect to Git → `ai-clock`.
   Framework: None. Build command: порожньо. Output directory: `public`.
6. Сайт з'явиться за адресою на кшталт https://ai-clock.pages.dev (назва може бути зайнята).
7. Впишіть свій email у `public/about.html`.
