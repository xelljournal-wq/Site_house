import sys, html
S = sys.argv[1]
NL = chr(10)
style = '''<style>
:root {
  --bg: #f6f7f5; --surface: #edefec; --ink: #1a1e20; --ink-2: #4c5458; --ink-3: #737b7f;
  --line: rgba(26,30,32,.14); --line-strong: rgba(26,30,32,.26);
  --accent: #2e4a3d; --accent-soft: #dfe7e2; --warn: #8a5a12; --warn-soft: #f4ead8;
  --font-display: "Tenor Sans", Georgia, serif;
  --font-body: "Golos Text", -apple-system, "Segoe UI", Roboto, sans-serif;
}
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
  --bg: #1d2123; --surface: #262b2e; --ink: #e9ece9; --ink-2: #b9c0c2; --ink-3: #8d9598;
  --line: rgba(233,236,233,.12); --line-strong: rgba(233,236,233,.24);
  --accent: #8fb9a3; --accent-soft: #2a3a32; --warn: #e0b56a; --warn-soft: #3a3122; color-scheme: dark; } }
:root[data-theme="dark"] {
  --bg: #1d2123; --surface: #262b2e; --ink: #e9ece9; --ink-2: #b9c0c2; --ink-3: #8d9598;
  --line: rgba(233,236,233,.12); --line-strong: rgba(233,236,233,.24);
  --accent: #8fb9a3; --accent-soft: #2a3a32; --warn: #e0b56a; --warn-soft: #3a3122; color-scheme: dark; }
* { box-sizing: border-box; }
body { background: var(--bg); color: var(--ink); font-family: var(--font-body); font-size: 16.5px; line-height: 1.6;
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); padding-block: 0 80px; }
.wrap { max-width: 780px; margin: 0 auto; }
h1, h2, h3 { font-family: var(--font-display); font-weight: 400; text-wrap: balance; line-height: 1.15; margin: 0; }
h1 { font-size: clamp(2.1rem, 1.4rem + 3vw, 3.3rem); letter-spacing: -.01em; }
h2 { font-size: clamp(1.55rem, 1.2rem + 1.4vw, 2.05rem); margin-bottom: 14px; }
h3 { font-size: 1.15rem; margin: 22px 0 8px; font-family: var(--font-body); font-weight: 600; }
p { margin: 0 0 12px; }
a { color: var(--accent); text-underline-offset: 3px; }
.muted { color: var(--ink-2); } .small { font-size: .9rem; color: var(--ink-3); }
header.top { padding-block: 52px 30px; border-bottom: 1px solid var(--line-strong); margin-bottom: 28px; }
header.top .lead { font-size: 1.1rem; color: var(--ink-2); margin-top: 16px; max-width: 40em; }
nav.toc { border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); padding-block: 12px; margin-bottom: 36px; }
nav.toc ol { margin: 0; padding-left: 22px; columns: 2; column-gap: 28px; font-size: .95rem; }
nav.toc li { margin-bottom: 4px; break-inside: avoid; }
@media (max-width: 560px) { nav.toc ol { columns: 1; } }
section.stage { border-top: 1px solid var(--line-strong); padding-top: 26px; margin-top: 40px; }
.stage__meta { display: flex; flex-wrap: wrap; gap: 6px 14px; align-items: baseline; margin-bottom: 6px; }
.stage__when { font-size: .85rem; color: var(--accent); font-weight: 600; letter-spacing: .02em; }
.stage__progress { margin-left: auto; font-size: .85rem; color: var(--ink-3); font-variant-numeric: tabular-nums; }
.note { background: var(--warn-soft); border-left: 3px solid var(--warn); padding: 12px 16px; margin: 14px 0; font-size: .95rem; }
.checks { list-style: none; padding: 0; margin: 10px 0 0; }
.checks li label { display: grid; grid-template-columns: 22px 1fr; gap: 12px; padding: 10px 0; border-bottom: 1px solid var(--line); cursor: pointer; }
.checks input { width: 18px; height: 18px; margin-top: 4px; accent-color: var(--accent); }
.checks input:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.checks b { font-weight: 600; }
.checks input:checked + span { color: var(--ink-3); }
.checks input:checked + span b { text-decoration: line-through; }
.rules { margin: 10px 0 0; padding: 0; list-style: none; border-top: 1px solid var(--line); }
.rules li { padding: 9px 0; border-bottom: 1px solid var(--line); display: grid; grid-template-columns: minmax(120px, 38%) 1fr; gap: 14px; }
.rules li span:first-child { color: var(--ink-2); }
@media (max-width: 560px) { .rules li { grid-template-columns: 1fr; gap: 2px; } }
.table-wrap { overflow-x: auto; border-top: 1px solid var(--line-strong); margin-top: 10px; }
table { border-collapse: collapse; width: 100%; min-width: 560px; font-size: .94rem; }
th, td { text-align: left; vertical-align: top; padding: 10px 12px 10px 0; border-bottom: 1px solid var(--line); }
th { font-weight: 600; font-size: .84rem; color: var(--ink-3); }
td.num { font-variant-numeric: tabular-nums; white-space: nowrap; }
.formula { font-family: var(--font-display); font-size: 1.25rem; padding: 14px 0; border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); margin: 10px 0; }
</style>'''
style = style.replace('</style>', '''.copy { font-family: ui-monospace, Menlo, monospace; font-size: .88rem; background: var(--surface); border: 1px solid var(--line); padding: 12px 14px; white-space: pre-wrap; word-break: break-word; margin: 8px 0 4px; }
.copybtn { font: inherit; font-size: .82rem; padding: 4px 10px; border: 1px solid var(--line-strong); background: var(--bg); color: var(--ink); cursor: pointer; }
.copybtn:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.field { display: grid; grid-template-columns: minmax(130px, 36%) 1fr; gap: 12px; padding: 8px 0; border-bottom: 1px solid var(--line); }
.field span:first-child { color: var(--ink-2); }
@media (max-width: 560px) { .field { grid-template-columns: 1fr; gap: 2px; } }
.grp { border-top: 1px solid var(--line-strong); padding-top: 18px; margin-top: 26px; }
ol.plain { padding-left: 20px; } ol.plain li { margin-bottom: 6px; }
</style>''')

def esc(t): return html.escape(t)
def copy(label, text):
    return ('<div class="small" style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-top:12px"><span>'
            + esc(label) + '</span><button class="copybtn" type="button">Скопировать</button></div><div class="copy">' + esc(text) + '</div>')
def fields(rows):
    return ''.join('<div class="field"><span>' + esc(a) + '</span><span>' + b + '</span></div>' for a, b in rows)

D = 'https://xn--80aaemplaikqwwh.xn--p1ai'
groups = [
 dict(name="Приточные клапаны КИВ-125", slug="kiv-125", disp="клапан-КИВ-125",
  kw=["приточный клапан в стену","приточный клапан кив","установка приточного клапана","приточный клапан 125","кив 125","приточный клапан в частном доме","приточные клапаны екатеринбург","клапан приточный стеновой","приточный клапан для дома","приточный клапан цена","приточный клапан в стену для дома","установка приточного клапана кив","потеют окна в доме","потеют пластиковые окна в доме"],
  minus=["оконный","клапан на окно","для пластиковых окон","балкон","машина","купить","своими руками","как установить"],
  h=["Приточный клапан КИВ-125 в стену с установкой","Потеют окна в доме? Поставим приточный клапан","Установка КИВ-125 в частном доме от 4 999 ₽","Свежий воздух без открытых окон: клапан КИВ-125"],
  t=["Утеплённый канал с фильтром, решётка и регулируемый оголовок. Звоните!","Меньше духоты и конденсата на окнах. Выезд до 200 км от Екатеринбурга.","Цена от 4 999 ₽ за простой монтаж. Точную стоимость назовём по фото."]),
 dict(name="Вентиляция в частном доме", slug="ventilyaciya-v-chastnom-dome", disp="частный-дом",
  kw=["вентиляция в частном доме","монтаж вентиляции в частном доме","установка вентиляции в частном доме","монтаж вентиляции в доме","установка вентиляции в доме","приточная вентиляция в частном доме","вытяжная вентиляция в частном доме","приточно вытяжная вентиляция в частном доме","вентиляция через стену в частном доме","вентиляция в частном доме в стене","монтаж вентиляции в екатеринбурге","вентиляция установка екатеринбург","монтаж вентиляции цена","стоимость монтажа вентиляции","вентиляция под ключ","монтаж вентиляции в бане","вентиляция в бане в парилке","приточная вентиляция в бане"],
  minus=["своими руками","как сделать","схема","правильная","трубы","газовая","котел","котла","котлов"],
  h=["Монтаж вентиляции в частном доме под ключ","Вентиляция в частном доме: приток и вытяжка","Сыро и душно в доме? Сделаем вентиляцию","Вентиляция в доме и бане — Екатеринбург и область"],
  t=["Осмотр, схема простыми словами, монтаж притока и вытяжки. Только частные дома.","Бани, котельные, санузлы и кухни. Выезд до 200 км от Екатеринбурга.","Ориентир по цене назовём по фото, точную стоимость после осмотра. Звоните!"]),
 dict(name="Вентиляция для газового котла", slug="ventilyaciya-gazovogo-kotla", disp="газовый-котёл",
  kw=["газовая вентиляция в частном доме","вентиляция газовых котлов в частном доме","вентиляция для газового котла в частном доме","вентиляция для газового котла","вентиляция в газовой котельной частного дома","вентиляция для газового котла установка","вентиляция через стену для газового котла"],
  minus=["своими руками","как сделать","диаметр","какие трубы","нормы","снип"],
  h=["Вентиляция для газового котла в частном доме","Вентиляция котельной: приток и вытяжка","Газовая служба требует вентиляцию? Сделаем"],
  t=["Приток через стену, вытяжной канал под потолком, вывод на крышу или в стену.","Котёл и газ подключает газовая служба, мы делаем вентиляцию помещения.","Ориентир по цене назовём по фото. Выезд до 200 км от Екатеринбурга."]),
 dict(name="Вытяжка в частном доме", slug="vytyazhka-v-chastnom-dome", disp="вытяжка",
  kw=["вытяжка в частном доме","вытяжка в стену в частном доме","вытяжка через стену в частном доме","вытяжка на улицу в частном доме","газовая вытяжка в частном доме","вытяжка в ванной в частном доме","вытяжка для кухни в частном доме","установка вытяжки в частном доме"],
  minus=["своими руками","как сделать","купить","встраиваемая","рециркуляция","угольный фильтр"],
  h=["Вытяжка в частном доме через стену или крышу","Вывод кухонной вытяжки на улицу в частном доме","Вытяжка в ванной и санузле частного дома"],
  t=["Канал с обратным клапаном и утеплением: не дует и не копится конденсат.","Кухня, санузел, ванная. Выезд до 200 км от Екатеринбурга. Звоните!","Ориентир по цене назовём по фото, точную стоимость после осмотра."]),
 dict(name="Вентиляция на крышу", slug="ventvyhody-na-krovlyu", disp="выход-на-крышу",
  kw=["вентиляция на крышу","вентиляционный выход на крышу","выход вентиляции на крышу","вентиляция на крыше частного дома","вентиляционный выход для металлочерепицы","вентиляционный выход утепленный","установка вентиляции на крыше","вентиляционный выход на кровлю"],
  minus=["купить","лаборатория","высота","своими руками","как сделать"],
  h=["Вывод вентиляции на крышу частного дома","Вентиляционный выход на крышу с установкой","Утеплённые вентвыходы на кровлю от 4 750 ₽"],
  t=["Проходной элемент под профиль и цвет кровли, герметичный узел. Звоните!","Металлочерепица, гибкая черепица, профнастил, плоская кровля.","Цена от 4 750 ₽ за простой монтаж. Выезд до 200 км от Екатеринбурга."]),
 dict(name="Дефлекторы на трубу", slug="turbodeflektory", disp="дефлекторы",
  kw=["дефлектор на трубу","дефлектор для дымохода","дефлектор для вентиляции","дефлектор вентиляционный","дефлектор для вентиляции на крышу","установка турбодефлектора","турбодефлектор на вентшахту"],
  minus=["капот","окна","стекла","салон","обдув","печки","ваз","рено","лада","киа","хендай","авто","машина","купить","своими руками","как снять"],
  h=["Дефлектор на трубу с установкой","Установка дефлектора на дымоход и вентиляцию","Турбодефлектор на вентшахту от 5 750 ₽"],
  t=["Усиливает тягу и закрывает канал от осадков. Подберём диаметр и высоту.","Сделаем переходник на кирпичную шахту. Выезд до 200 км от Екатеринбурга.","Цена от 5 750 ₽ за простой монтаж. Точную стоимость назовём по фото."]),
 dict(name="Колпаки и кожухи на трубу", slug="kozhuhi-dlya-dymohodov", disp="колпаки",
  kw=["колпак на трубу","колпак на трубу дымохода","колпак на кирпичную трубу","колпак на печную трубу","колпак на вентиляционную трубу","колпак на трубу бани","кожух на трубу дымохода","кожух на дымоход"],
  minus=["купить","своими руками","как сделать","чертеж","размеры"],
  h=["Колпак на трубу дымохода с установкой","Колпак и кожух на кирпичную трубу по размеру","Колпак на трубу от 5 999 ₽ с монтажом"],
  t=["Закроем трубу от дождя и снега, защитим кладку. В цвет кровли.","Замер, изготовление и монтаж с примыканием к кровле. Звоните!","Цена от 5 999 ₽ за простой монтаж. Выезд до 200 км от Екатеринбурга."]),
]
for g in groups:
    for x in g['h']: assert len(x) <= 56, (x, len(x))
    for x in g['t']: assert len(x) <= 81, (x, len(x))

minus_all = ["квартира","многоквартирный","офис","промышленная","производственная","цех","ресторан","магазин","здание","кондиционер","кондиционирование","сплит","противодымная","противопожарная","пожарная","натяжной потолок","скрытого монтажа","плитка","смета","расценки","гэсн","сп","снип","оквэд","окпд","договор","акт","технологическая карта","документация","вакансия","вакансии","специальность","обучение","своими руками","инструкция","видео","скачать","бесплатно","москва","спб","питер","краснодар","омск","сочи","казань","бу","авито","баста","басту","кубаста"]
exclude = ["Серов","Краснотурьинск","Карпинск","Волчанск","Североуральск","Ивдель","Качканар","Нижняя Тура","Лесной","Тавда","Туринск","Гари","Новая Ляля","Верхотурье"]

P = []
P.append('<title>Настройка Директа «Вектор климата»</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Tenor+Sans&family=Golos+Text:wght@400;500;600&display=swap">\n')
P.append(style)
P.append('''
<div class="wrap">
  <header class="top">
    <p class="small">векторклимата.рф · Яндекс Директ · пошаговая инструкция · 27 ноября 2026</p>
    <h1>Настройка Яндекс Директа под запуск в субботу</h1>
    <p class="lead">Делаете всё по шагам сейчас, кампания сохраняется черновиком. В субботу пополняете баланс и нажимаете «Запустить». Фразы и тексты собраны по Вордстату по Свердловской области, их можно копировать кнопкой.</p>
  </header>
  <nav class="toc" aria-label="Шаги"><ol>
    <li><a href="#econ">Экономика: сколько платить</a></li>
    <li><a href="#s1">Шаг 1. Убрать старые группы</a></li>
    <li><a href="#s2">Шаг 2. Настройки кампании</a></li>
    <li><a href="#s3">Шаг 3. Семь групп объявлений</a></li>
    <li><a href="#s4">Шаг 4. Проверка перед запуском</a></li>
    <li><a href="#s5">Шаг 5. Суббота: запуск</a></li>
    <li><a href="#s6">Шаг 6. Первые 10 дней</a></li>
  </ol></nav>

  <section class="stage" id="econ">
    <h2>Экономика: сколько можно платить за заявку</h2>
    <div class="formula">20 000 ₽ × доля прибыли × 10% = прибыль с одной заявки</div>
    <div class="table-wrap"><table>
      <thead><tr><th>Прибыль с заказа</th><th>Прибыль с 1 заявки</th><th>Платить за заявку не больше</th></tr></thead>
      <tbody>
        <tr><td class="num">40% = 8 000 ₽</td><td class="num">800 ₽</td><td class="num">≈ 500 ₽</td></tr>
        <tr><td class="num">50% = 10 000 ₽</td><td class="num">1 000 ₽</td><td class="num">≈ 600 ₽</td></tr>
        <tr><td class="num">60% = 12 000 ₽</td><td class="num">1 200 ₽</td><td class="num">≈ 750 ₽</td></tr>
      </tbody>
    </table></div>
    <p>Ориентир: <b>заявка не дороже 600 ₽</b>. Цель — 10 заявок в месяц, это около 6 000 ₽. На старт закладываем <b>5 000 ₽ в неделю</b>: первые дни уходят на чистку мусора, и заявка в начале дороже.</p>
    <p class="small">Долю прибыли Ильяс пока не назвал, в расчёте взята середина, 50%. Если назовёт другую, поменяем ценность цели в шаге 2.</p>
  </section>

  <section class="stage" id="s1">
    <h2>Шаг 1. Убрать старые группы</h2>
    <p>Кампания № 716668503 «Поиск — вентиляция, Свердловская обл.» уже есть, в ней 4 старые группы с плохими фразами. Кампанию оставляем, группы удаляем.</p>
    <ol class="plain">
      <li>direct.yandex.ru → слева «Кампании» → вверху вкладка <b>«Группы»</b>.</li>
      <li>Отметьте галочками 4 группы: «Приточные клапаны КИВ-125», «Вентвыходы на кровлю», «Турбодефлекторы», «Кожухи для дымоходов».</li>
      <li>Внизу «Действия» → <b>«Удалить»</b>. Черновики удаляются без последствий.</li>
    </ol>
  </section>

  <section class="stage" id="s2">
    <h2>Шаг 2. Настройки кампании</h2>
    <p>Вкладка «Кампании» → наведите на кампанию → <b>«Редактировать»</b>. Выставьте:</p>
''')
P.append(fields([
  ("Название","Поиск — вентиляция, Свердловская обл."),
  ("Что продвигаем","https://векторклимата.рф"),
  ("Места показа","Только <b>Поиск</b>. Рекламная сеть, Карты, мессенджеры выключены"),
  ("Стратегия","<b>Максимум кликов</b> на первые 2 недели: пока нет заявок, стратегии на конверсии не на чем учиться"),
  ("Бюджет","<b>5 000 ₽ в неделю</b>"),
  ("Средняя цена клика","<b>70 ₽</b>. Если через 2–3 дня мало показов, поднимаем до 90 ₽"),
  ("Счётчик Метрики","114652723 (векторклимата.рф)"),
  ("Цели","«Звонок: клик по телефону» и «Написать в MAX», ценность каждой <b>600 ₽</b>"),
  ("Коллтрекинг","Выключен"),
  ("Расписание","Почасовая настройка, часовой пояс <b>Екатеринбург</b>, Пн–Пт 8:00–18:00, Сб и Вс выключены"),
  ("Персонализация (Neuro Ads)","Выключена"),
  ("Автоприменение рекомендаций","Выключено"),
]))
P.append(copy("Параметры URL", "utm_source=yandex&utm_medium=cpc&utm_campaign={campaign_id}&utm_group={gbid}&utm_term={keyword}"))
P.append('<h3>Уточнения (на всю кампанию)</h3>')
P.append(copy("Уточнения, каждое отдельно", NL.join(["Подбор под ваш дом","Только частные дома","Выезд до 200 км от Екб","Цену назовём по фото"])))
P.append('<h3>Быстрые ссылки (на всю кампанию)</h3><div class="table-wrap"><table><thead><tr><th>Заголовок</th><th>Описание</th><th>Ссылка</th></tr></thead><tbody>')
for a, b, c in [("Приточные клапаны","Свежий воздух без открытых окон, от 4 999 ₽","kiv-125"),("Вентиляция в доме","Приток и вытяжка в частном доме и бане","ventilyaciya-v-chastnom-dome"),("Для газового котла","Вентиляция котельной в частном доме","ventilyaciya-gazovogo-kotla"),("Колпаки и дефлекторы","На дымоход и вентшахту, от 5 750 ₽","turbodeflektory")]:
    P.append('<tr><td>' + a + '</td><td>' + b + '</td><td>' + D + '/uslugi/' + c + '/</td></tr>')
P.append('</tbody></table></div><h3>Минус-фразы на всю кампанию</h3>')
P.append(copy("Минус-фразы кампании (через запятую)", ", ".join(minus_all)))
P.append('<p>Нажмите <b>«Сохранить»</b>, не «Запустить».</p></section>')
P.append('''
  <section class="stage" id="s3">
    <h2>Шаг 3. Семь групп объявлений</h2>
    <p>Для каждой группы: вкладка «Группы» → <b>«Добавить группу»</b> → кампания «Поиск — вентиляция…». Во всех группах одинаково:</p>
''')
P.append(fields([
  ("Регион","«Свердловская область», и в том же поле исключить: " + ", ".join(exclude)),
  ("Сценарий","Вся заинтересованная аудитория"),
  ("Автотаргетинг","Оставить: в этом типе кампании он не отключается, его сужают минус-фразы"),
  ("Тип объявления","Комбинаторное"),
  ("Картинки","Для поиска не обязательны, можно пропустить"),
]))
for i, g in enumerate(groups, 1):
    url = D + '/uslugi/' + g['slug'] + '/'
    P.append('<div class="grp"><h3>Группа ' + str(i) + '. ' + esc(g['name']) + '</h3>')
    P.append(fields([("Название группы", esc(g['name'])), ("Ссылка в объявлении", esc(url)), ("Отображаемая ссылка", esc(g['disp']))]))
    P.append(copy("Ключевые фразы (" + str(len(g['kw'])) + ")", ", ".join(g['kw'])))
    P.append(copy("Минус-фразы группы", ", ".join(g['minus'])))
    P.append(copy("Заголовки, каждый отдельно (до 56 знаков)", NL.join(g['h'])))
    P.append(copy("Тексты, каждый отдельно (до 81 знака)", NL.join(g['t'])))
    P.append('</div>')
P.append('''
    <p style="margin-top:20px">После каждой группы внизу <b>«Добавить объявление»</b> → заполнить → <b>«Сохранить изменения»</b>. Кнопку «Запустить кампанию» до субботы не нажимать.</p>
    <div class="note">В полях заголовков и текстов не нажимайте Enter после текста, иначе добавится перенос строки. Кликайте в следующее пустое поле «Добавьте N из 7».</div>
  </section>

  <section class="stage" id="s4" data-phase>
    <div class="stage__meta"><span class="stage__when">До субботы</span><span class="stage__progress" data-progress></span></div>
    <h2>Шаг 4. Проверка перед запуском</h2>
    <ul class="checks">
      <li><label><input type="checkbox" id="k1"><span><b>7 групп, в каждой одно объявление</b><br>Вкладка «Объявления»: 7 строк со статусом «Черновик».</span></label></li>
      <li><label><input type="checkbox" id="k2"><span><b>В каждом объявлении своя ссылка</b><br>Клапаны ведут на /kiv-125/, котлы на /ventilyaciya-gazovogo-kotla/ и так далее.</span></label></li>
      <li><label><input type="checkbox" id="k3"><span><b>Прогноз бюджета</b><br>«Инструменты» → «Прогноз бюджета». Если у фразы клик дороже 150 ₽, напишите мне, решим, оставлять ли её.</span></label></li>
      <li><label><input type="checkbox" id="k4"><span><b>Данные рекламодателя заполнены</b><br>Красной надписи слева нет.</span></label></li>
      <li><label><input type="checkbox" id="k5"><span><b>Ильяс берёт трубку Пн–Пт 8–18</b><br>И перезванивает на пропущенные в течение 10 минут.</span></label></li>
      <li><label><input type="checkbox" id="k6"><span><b>Таблица заявок готова</b><br>Дата, откуда узнали, услуга, заказ да/нет, сумма.</span></label></li>
    </ul>
  </section>

  <section class="stage" id="s5">
    <h2>Шаг 5. Суббота: запуск</h2>
    <ol class="plain">
      <li>Слева «Пополнить» → сумма на 2–3 недели, например <b>12–15 тыс. ₽</b>.</li>
      <li>Вкладка «Кампании» → наведите на кампанию → <b>«Запустить»</b>.</li>
      <li>Объявления уйдут на модерацию, обычно на несколько часов. По расписанию показы начнутся в понедельник в 8:00.</li>
      <li>Если объявление отклонят, Директ напишет причину. Пришлите её мне.</li>
    </ol>
  </section>

  <section class="stage" id="s6">
    <h2>Шаг 6. Первые 10 дней</h2>
    <ul class="rules">
      <li><span>Каждый день</span><span>«Статистика» → «Поисковые запросы»: всё лишнее (квартиры, своими руками, другие города, покупка товара) добавляем в минус-фразы</span></li>
      <li><span>День 3</span><span>Если показов мало, средняя цена клика 70 → 90 ₽</span></li>
      <li><span>Группа потратила 1 200 ₽ без единой заявки</span><span>Останавливаем группу, разбираем запросы и страницу</span></li>
      <li><span>Заявка дешевле 600 ₽</span><span>Добавляем бюджет по 20–30% в неделю</span></li>
      <li><span>Набралось 10–15 заявок</span><span>Переключаем стратегию на «Максимум конверсий», цена заявки 600 ₽</span></li>
      <li><span>Через 2 недели</span><span>Добавляем кампанию в РСЯ на тех, кто был на сайте и не позвонил</span></li>
    </ul>
  </section>
</div>
<script>
document.querySelectorAll('.copybtn').forEach(function (b) { b.addEventListener('click', async function () {
  var box = b.parentElement.nextElementSibling, t = box.textContent;
  try { await navigator.clipboard.writeText(t); b.textContent = 'Скопировано'; }
  catch (e) { var r = document.createRange(); r.selectNodeContents(box); var s = getSelection(); s.removeAllRanges(); s.addRange(r); b.textContent = 'Выделено, нажмите Cmd+C'; }
  setTimeout(function () { b.textContent = 'Скопировать'; }, 1800);
}); });
(function () { var K = 'vk-direct-guide', s = {}; try { s = JSON.parse(localStorage.getItem(K) || '{}'); } catch (e) {}
  var bx = document.querySelectorAll('.checks input'); bx.forEach(function (b) { if (s[b.id]) b.checked = true; });
  function up() { document.querySelectorAll('[data-phase]').forEach(function (p) { var a = p.querySelectorAll('input'), el = p.querySelector('[data-progress]'); if (el) el.textContent = Array.prototype.filter.call(a, function (x) { return x.checked; }).length + ' из ' + a.length; }); }
  bx.forEach(function (b) { b.addEventListener('change', function () { s[b.id] = b.checked; try { localStorage.setItem(K, JSON.stringify(s)); } catch (e) {} up(); }); }); up();
})();
</script>
''')
open(S + '/nastrojka-direkta.html', 'w', encoding='utf-8').write(''.join(P))
print('ok')
