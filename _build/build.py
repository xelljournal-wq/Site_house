#!/usr/bin/env python3
"""Собирает весь сайт: главную, страницы услуг /uslugi/<slug>/ и sitemap.xml.
Запуск из корня проекта: python3 _build/build.py

Все факты (цены, отзывы, контакты) — только подтверждённые владельцем.
Цены и услуги для калькулятора берутся из SERVICES ниже и попадают в страницу как JSON."""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOMAIN = "https://xn--80aaemplaikqwwh.xn--p1ai"
V = "34"  # версия статики: менять при каждом изменении css/js

PHONE = "+79638555008"
PHONE_TXT = "+7 (963) 855-50-08"
HOURS = "Пн–Пт, 8:00–18:00"
MAX = "https://max.ru/u/f9LHodD0cOJ-I2c5GvvgMV4BQCZMem87lvZ4GcqRK_pRCQoFt9h_9IcK-Cg"
AVITO = "https://www.avito.ru/user/4b0811a6f3a4abbb8cac58a69ba3a711/profile"
YA_REVIEW = "https://yandex.ru/maps/org/109398921881/reviews/?add-review=true"
AREA = "Екатеринбург и до 200 км"

e = html.escape


def fmt(n):
    return f"{n:,}".replace(",", " ")


def pic(name, sizes, w, h, alt, widths=(480, 800, 960), lazy=True, cls="", eager_hi=False):
    """<picture> с webp и jpg; name без суффикса ширины."""
    ws = [x for x in widths if os.path.exists(os.path.join(ROOT, "assets/img", f"{name}-{x}.jpg"))]
    webp = ", ".join(f"/assets/img/{name}-{x}.webp {x}w" for x in ws)
    jpg = ", ".join(f"/assets/img/{name}-{x}.jpg {x}w" for x in ws)
    mid = ws[1] if len(ws) > 1 else ws[0]
    load = ' fetchpriority="high"' if eager_hi else (' loading="lazy" decoding="async"' if lazy else "")
    c = f' class="{cls}"' if cls else ""
    return (f'<picture{c}><source type="image/webp" srcset="{webp}" sizes="{sizes}">'
            f'<img src="/assets/img/{name}-{mid}.jpg" srcset="{jpg}" sizes="{sizes}" width="{w}" height="{h}" alt="{e(alt)}"{load}></picture>')


# ---------------------------------------------------------------- данные
SERVICES = [
  dict(slug="ventvyhody-na-krovlyu", price=4750, unit=("выход", "выхода", "выходов"), per="за выход", detail="roof",
    nav="Вентвыходы на кровлю", short="Вентвыход на кровлю",
    card="Выводим вытяжку и канализационный стояк через кровлю. Проходку подбираем под профиль и цвет покрытия.",
    photo=("metal-tile-vent", 960, 1280, "Вентиляционный выход с проходным элементом на металлочерепице во время монтажа"),
    title="Монтаж вентиляционных выходов на кровлю",
    h1="Вентиляционные выходы на кровлю",
    desc="Монтаж вентиляционных выходов и вывод канализационного стояка через кровлю в Свердловской области. Проходные элементы под гибкую черепицу, металлочерепицу, профнастил и плоскую кровлю.",
    lead="Выводим вытяжку и канализационный стояк через кровлю. Проходной элемент подбираем под профиль и цвет покрытия, узел герметизируем, чтобы не было протечек и конденсата под кровлей.",
    when=["На чердаке или под кровлей собирается конденсат, мокнет утеплитель",
          "В доме тянет запахом канализации: стояк не выведен наружу или выведен неправильно",
          "Вытяжка в кухне или санузле работает слабо",
          "Строите дом или перекрываете крышу и нужно вывести новые каналы",
          "Течёт вокруг старого выхода"],
    work=["Смотрим кровлю и каналы, подбираем проходной элемент под ваше покрытие",
          "Ставим проходку и вентвыход, герметизируем примыкание",
          "Выводим фановую трубу канализации, вытяжки кухни и санузлов",
          "Где нужно, ставим утеплённые выходы, чтобы внутри трубы не копился конденсат",
          "Если естественной тяги мало, ставим выход с вентилятором"],
    spec="Гибкая черепица, металлочерепица, профнастил, фальц, плоская кровля",
    faq=[("Зачем утеплённый вентвыход?", "Тёплый влажный воздух из дома остывает в холодной трубе, и на стенках выпадает конденсат. Он стекает обратно или замерзает. Утеплённый выход держит трубу тёплой, и конденсата намного меньше."),
         ("Не будет ли протекать?", "Проходной элемент повторяет профиль кровли, а примыкание мы герметизируем. Именно поэтому элемент подбираем под конкретное покрытие, а не ставим универсальный."),
         ("Можно ли делать зимой?", "Да, среди наших объектов есть смонтированные зимой. Условия обсуждаем после осмотра кровли."),
         ("Сколько стоит?", "От 4 750 ₽ за выход при простом монтаже без лесов. Зависит от кровли, высоты и количества выходов. Ориентир назовём по фото, точную стоимость после осмотра.")]),
  dict(slug="kiv-125", price=4999, unit=("клапан", "клапана", "клапанов"), per="за клапан", detail="wall",
    nav="Приточные клапаны КИВ-125", short="Приточный клапан КИВ-125",
    card="Свежий воздух при закрытых окнах: утеплённый канал Ø 125 мм с фильтром и регулируемым оголовком.",
    photo=None,
    title="Установка приточного клапана КИВ-125",
    h1="Приточные клапаны КИВ-125",
    desc="Установка приточных клапанов КИВ-125 в стену частного дома в Свердловской области. Свежий воздух без открытых окон, меньше конденсата на стёклах.",
    lead="Свежий воздух в комнату при закрытых окнах. Делаем в наружной стене отверстие Ø 125 мм, ставим утеплённый канал с фильтром, снаружи решётку, внутри регулируемый оголовок.",
    when=["Потеют окна, особенно зимой",
          "В спальне душно утром, хотя окна закрыты",
          "В углах появляется плесень, пахнет сыростью",
          "Поставили пластиковые окна, и в доме стало тяжело дышать"],
    work=["Смотрим комнату и вытяжные каналы: приток работает, только когда воздуху есть куда уходить",
          "Выбираем место в наружной стене, обычно рядом с окном или за радиатором",
          "Делаем отверстие Ø 125 мм",
          "Ставим утеплённый канал с фильтром, наружную решётку и внутренний регулируемый оголовок",
          "Убираем за собой и показываем, как регулировать поток"],
    spec="Кирпич, газобетон, брус и каркас, спальни, детские, гостиные",
    faq=[("Не будет ли холодно зимой?", "Поток регулируется оголовком, его можно уменьшить или перекрыть в сильный мороз. Место ставим так, чтобы холодный воздух успевал смешаться с тёплым, например рядом с радиатором."),
         ("Зачем клапан, если можно открыть окно?", "Открытое окно даёт сквозняк и выстуживает комнату, а клапан даёт небольшой постоянный приток без открытой створки. Фильтр задерживает пыль с улицы."),
         ("Будет ли работать без вытяжки?", "Нет. Свежий воздух заходит, когда отработанный уходит через вытяжные каналы. Поэтому сначала проверяем тягу в доме."),
         ("Сколько стоит?", "От 4 999 ₽ за клапан. Зависит от материала и толщины стены и количества клапанов. Ориентир назовём по фото, точную стоимость после осмотра.")]),
  dict(slug="turbodeflektory", price=5750, unit=("шахта", "шахты", "шахт"), per="за шахту", detail="",
    nav="Турбодефлекторы", short="Турбодефлектор или дефлектор",
    card="Усиливают тягу за счёт ветра и закрывают канал от осадков. Подбираем диаметр и высоту под шахту.",
    photo=("turbo-deflectors", 768, 1024, "Турбодефлекторы и колпаки на кирпичных вентшахтах плоской кровли"),
    title="Установка турбодефлекторов и дефлекторов",
    h1="Турбодефлекторы и дефлекторы",
    desc="Установка турбодефлекторов и дефлекторов на вентшахты и трубы в Свердловской области. Подбор диаметра и высоты, монтаж на кирпичные шахты.",
    lead="Турбодефлектор усиливает тягу за счёт ветра и закрывает канал от дождя и снега. Ставим на вентшахты и трубы, подбираем диаметр и высоту под ваш канал.",
    when=["Слабая тяга в вентканалах, в доме душно и влажно",
          "Иногда тянет обратно: запахи с улицы или из шахты",
          "В канал попадает дождь и снег",
          "Старый колпак или дефлектор проржавел"],
    work=["Смотрим шахту или трубу, меряем сечение",
          "Подбираем турбодефлектор или неподвижный дефлектор под задачу",
          "Для кирпичных шахт делаем переходник с шахты на круглый патрубок",
          "Монтируем и проверяем, что ротор вращается свободно"],
    spec="Вентшахты, трубы, нержавеющая и оцинкованная сталь",
    faq=[("Чем турбодефлектор отличается от обычного дефлектора?", "Турбодефлектор вращается от ветра и создаёт разрежение в канале, поэтому тяга сильнее. Обычный дефлектор неподвижен: он защищает канал от осадков и помогает тяге за счёт формы."),
         ("Можно ли поставить турбодефлектор на дымоход?", "Зависит от того, что за отопитель подключён к трубе. Для дымоходов подбираем решение после осмотра, а не ставим турбодефлектор по умолчанию."),
         ("Сколько стоит?", "От 5 750 ₽. Зависит от диаметра, материала и количества шахт. Ориентир назовём по фото, точную стоимость после осмотра.")]),
  dict(slug="kozhuhi-dlya-dymohodov", price=5999, unit=("труба", "трубы", "труб"), per="за трубу", detail="",
    nav="Кожухи для дымоходов", short="Кожух или колпак на трубу",
    card="Закрываем кирпичную трубу от дождя и снега. Делаем по размеру трубы, в цвет кровли.",
    photo=("chimney-casing", 960, 1280, "Кожух дымохода с зонтом из нержавеющей стали на кровле зимой"),
    title="Кожухи и колпаки для дымоходов и вентшахт",
    h1="Кожухи и колпаки для дымоходов и вентшахт",
    desc="Изготовление и монтаж кожухов и колпаков на дымоходы и вентшахты по размеру трубы, в цвет кровли. Свердловская область.",
    lead="Закрываем трубу от дождя и снега, продлеваем жизнь кладке и придаём кровле законченный вид. Изготавливаем по размеру трубы, в цвет кровли.",
    when=["Кирпич трубы крошится и намокает",
          "Течёт по трубе или в месте примыкания к кровле",
          "Старая труба портит вид новой кровли",
          "Нужен зонт или оголовок от осадков"],
    work=["Замеряем трубу и примыкание",
          "Изготавливаем кожух по размеру, в цвет кровли",
          "Ставим зонт или жалюзийный оголовок",
          "Монтируем кожух и делаем примыкание к кровле"],
    spec="По размеру трубы, в цвет кровли, зонты и оголовки",
    faq=[("Зачем кожух, если труба целая?", "Кирпичная кладка на крыше постоянно мокнет и промерзает, и со временем разрушается. Кожух защищает её от воды, а заодно выглядит аккуратно."),
         ("Можно ли в цвет кровли?", "Да, кожух делаем в цвет покрытия, чтобы труба смотрелась частью крыши."),
         ("Сколько стоит?", "От 5 999 ₽. Зависит от размеров трубы, высоты и оголовка. Ориентир назовём по фото, точную стоимость после замера.")]),
  dict(slug="ventilyaciya-v-chastnom-dome", nav="Вентиляция в частном доме", short="Вентиляция дома или бани", detail="text",
    card="Находим, откуда сырость и духота, рисуем схему простыми словами и монтируем приток и вытяжку.",
    photo=("shingle-winter", 720, 1280, "Вентиляционный выход и аэратор на гибкой черепице частного дома зимой"),
    title="Монтаж вентиляции в частном доме под ключ",
    h1="Вентиляция в частном доме",
    desc="Монтаж вентиляции в частном и загородном доме под ключ в Екатеринбурге и до 200 км: приток и вытяжка, вывод через стену и крышу, бани, котельные. Осмотр, схема, монтаж.",
    lead="Делаем вентиляцию в частных и загородных домах: смотрим дом, находим, откуда сырость и духота, показываем схему простыми словами и монтируем приток и вытяжку. Квартиры не берём, работаем только с домами.",
    when=["В доме сыро и душно, потеют окна, появилась плесень",
          "Строите дом и хотите заложить вентиляцию сразу",
          "Утеплили дом или поставили пластиковые окна, и стало тяжело дышать",
          "Нужна вентиляция в бане, котельной, санузле или на кухне",
          "Старые каналы не тянут или выведены неправильно"],
    work=["Осматриваем дом и существующие каналы, проверяем тягу",
          "Считаем, сколько воздуха нужно каждой комнате",
          "Рисуем схему: где приток через стену, где вытяжка, где выходы на крышу",
          "Подбираем клапаны, вентиляторы, выходы и дефлекторы под бюджет",
          "Монтируем, проверяем и объясняем, как пользоваться"],
    spec="Частные и загородные дома, бани, котельные, санузлы и кухни",
    faq=[("Вы делаете вентиляцию в квартирах?", "Нет, только в частных и загородных домах, банях и котельных в пределах 200 км от Екатеринбурга."),
         ("Можно делать по частям?", "Да. Часто начинаем с самого нужного, например с клапанов в спальнях или вытяжки в санузле, а остальное делаем по схеме позже."),
         ("Делаете вентиляцию в бане?", "Да: приток и вытяжку в парилке и помывочной, вывод через стену или крышу."),
         ("Сколько стоит?", "Зависит от площади, количества комнат и того, что уже есть в доме. По фото назовём ориентир, после осмотра посчитаем по этапам.")]),
  dict(slug="ventilyaciya-gazovogo-kotla", nav="Вентиляция для газового котла", short="Вентиляция котельной", detail="text",
    card="Приток через стену и вытяжка с выводом на крышу или в стену для помещения с газовым котлом.",
    photo=("snow-vent", 960, 1280, "Вентиляционный выход на заснеженной кровле частного дома"),
    title="Вентиляция для газового котла и котельной в частном доме",
    h1="Вентиляция для газового котла",
    desc="Вентиляция котельной и помещения с газовым котлом в частном доме: приток через стену, вытяжка, вывод на крышу. Екатеринбург и до 200 км.",
    lead="Котлу нужен постоянный приток свежего воздуха, а помещению — вытяжка. Делаем вентиляцию котельной в частном доме: приток через стену, вытяжной канал под потолком и вывод на крышу или через стену.",
    when=["Ставите газовый котёл и нужна вентиляция помещения",
          "В котельной душно, пахнет, котёл плохо горит",
          "Газовая служба указала на недостаточную вентиляцию",
          "Переносите котёл в отдельное помещение"],
    work=["Смотрим помещение и котёл, проверяем существующие каналы",
          "Делаем приток: отверстие в наружной стене с решёткой",
          "Делаем вытяжку: канал под потолком с выводом на крышу или через стену",
          "Утепляем выходы, чтобы не копился конденсат",
          "Проверяем тягу"],
    spec="Котельные и помещения с газовыми котлами в частных домах",
    faq=[("Вы подключаете сам котёл и газ?", "Нет. Подключение котла и газа делает газовая служба или организация с допуском. Мы делаем вентиляцию помещения: приток и вытяжку."),
         ("Зачем отдельный приток, если есть форточка?", "Форточку зимой закрывают, а котлу воздух нужен постоянно. Приток в стене работает всегда."),
         ("Сколько стоит?", "Зависит от помещения, толщины стены и длины канала. По фото назовём ориентир, точную стоимость после осмотра.")]),
  dict(slug="vytyazhka-v-chastnom-dome", nav="Вытяжка в частном доме", short="Вытяжка: кухня, санузел", detail="text",
    card="Выводим вытяжку кухни, санузла и ванной на улицу через стену или крышу, с обратным клапаном.",
    photo=("attic-duct", 960, 1280, "Вытяжной канал на холодном чердаке частного дома, выведенный к кровле"),
    title="Вытяжка в частном доме: кухня, санузел, вывод через стену",
    h1="Вытяжка в частном доме",
    desc="Монтаж вытяжки в частном доме: вывод кухонной вытяжки на улицу через стену или крышу, вытяжка в санузле и ванной. Екатеринбург и до 200 км.",
    lead="Выводим вытяжку на улицу через стену или крышу: от кухонной вытяжки, из санузла и ванной. С обратным клапаном, чтобы зимой не дуло обратно, и с утеплением, чтобы не копился конденсат.",
    when=["Кухонная вытяжка гонит воздух некуда или в общий канал",
          "В ванной и санузле сыро, зеркала запотевают",
          "Нужно вывести вытяжку на улицу через стену",
          "В доме нет вытяжных каналов"],
    work=["Смотрим, где удобнее вывести: через стену или через крышу",
          "Делаем отверстие и прокладываем канал",
          "Ставим обратный клапан и наружную решётку или выход на кровлю",
          "Утепляем канал там, где он идёт по холоду",
          "Подключаем вытяжку или вентилятор и проверяем тягу"],
    spec="Кухни, санузлы, ванные, котельные в частных домах",
    faq=[("Через стену или через крышу?", "Через стену короче и проще. Через крышу — когда стена неудобна или нужен вывод из нескольких комнат. Скажем после осмотра."),
         ("Будет ли дуть с улицы?", "На канал ставим обратный клапан, он пропускает воздух только наружу."),
         ("Сколько стоит?", "Зависит от длины канала, толщины стены и способа вывода. По фото назовём ориентир.")]),
]
BY = {s["slug"]: s for s in SERVICES}

# Квиз: шаг 1 — что интересует (порядок и подписи для человека, id — slug услуги, чтобы страницы услуг
# и кнопки «Рассчитать» выбирали нужный вариант), шаг 2 — этап дома, шаг 3 — населённый пункт, шаг 4 — контакты.
QUIZ = [("ventilyaciya-v-chastnom-dome", "Вентиляция частного дома"),
        ("ventvyhody-na-krovlyu", "Вентвыход на крышу"),
        ("turbodeflektory", "Дефлектор или турбодефлектор"),
        ("kozhuhi-dlya-dymohodov", "Кожух или колпак на трубу"),
        ("kiv-125", "Приточный клапан в стену"),
        ("ventilyaciya-gazovogo-kotla", "Вентиляция котельной"),
        ("vytyazhka-v-chastnom-dome", "Вытяжка: кухня, санузел"),
        ("consult", "Другое или нужна консультация")]
STAGES = ["Уже построен", "Строится", "Пока планируется"]
CALC = {"services": [{"id": sid, "name": name, "price": BY[sid].get("price") if sid in BY else None} for sid, name in QUIZ]}

# Симптомы → услуги. Формулировки из блоков «Когда это нужно» на страницах услуг.
PROBLEMS = [
  ("Потеют окна, в спальне душно", "Приточный клапан в стене: свежий воздух без открытой форточки", "kiv-125"),
  ("Конденсат на чердаке, мокнет утеплитель", "Утеплённый вентвыход на кровлю с герметичной проходкой", "ventvyhody-na-krovlyu"),
  ("Пахнет канализацией", "Выводим фановый стояк через кровлю правильно", "ventvyhody-na-krovlyu"),
  ("Слабая тяга в вентшахтах", "Турбодефлектор усиливает тягу за счёт ветра", "turbodeflektory"),
  ("Крошится и намокает кирпич трубы", "Кожух по размеру трубы, в цвет кровли", "kozhuhi-dlya-dymohodov"),
  ("Нужна вентиляция котельной, бани или кухни", "Приток через стену, вытяжка на крышу или в стену", "ventilyaciya-v-chastnom-dome"),
]

# ---------------------------------------------------------------- общие куски
ICONS = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <symbol id="i-logo" viewBox="0 0 36 36"><rect width="36" height="36" rx="3" fill="currentColor"/><g fill="none" stroke="var(--logo-ink,#F3F1EC)" stroke-width="2.4" stroke-linecap="square"><path d="M7.5 26 18 15.5 28.5 26"/><path d="M18 30V8"/><path d="M13 13l5-5 5 5"/></g></symbol>
  <symbol id="i-chat" viewBox="0 0 20 20"><path d="M10 3c4.1 0 7 2.6 7 6s-2.9 6-7 6c-.8 0-1.6-.1-2.3-.3L4 16.5l.9-3.1C3.7 12.3 3 10.8 3 9c0-3.4 2.9-6 7-6Z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></symbol>
  <symbol id="i-phone" viewBox="0 0 20 20"><path d="M6.6 3h-2A1.6 1.6 0 0 0 3 4.7C3.3 11 9 16.7 15.3 17a1.6 1.6 0 0 0 1.7-1.6v-2l-3.2-1.4-1.5 1.5a8.6 8.6 0 0 1-4.8-4.8l1.5-1.5L7.6 4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></symbol>
  <symbol id="i-star" viewBox="0 0 20 20"><path d="m10 2.5 2.3 4.8 5.2.7-3.8 3.6.9 5.2L10 14.3l-4.6 2.5.9-5.2-3.8-3.6 5.2-.7L10 2.5Z" fill="currentColor"/></symbol>
  <symbol id="i-arrow" viewBox="0 0 20 20"><path d="M4 10h11M11 5.5 15.5 10 11 14.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></symbol>
  <symbol id="i-close" viewBox="0 0 20 20"><path d="m5 5 10 10M15 5 5 15" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></symbol>
  <symbol id="i-left" viewBox="0 0 20 20"><path d="M12.5 4 6.5 10l6 6" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></symbol>
  <symbol id="i-right" viewBox="0 0 20 20"><path d="m7.5 4 6 6-6 6" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></symbol>
  <symbol id="i-out" viewBox="0 0 20 20"><path d="M7 13 14 6M8 6h6v6" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></symbol>
  <symbol id="i-camera" viewBox="0 0 20 20"><path d="M3 7.2c0-.9.7-1.6 1.6-1.6h1.9l1.2-2h4.6l1.2 2h1.9c.9 0 1.6.7 1.6 1.6v7.2c0 .9-.7 1.6-1.6 1.6H4.6c-.9 0-1.6-.7-1.6-1.6V7.2Z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/><circle cx="10" cy="10.6" r="2.8" fill="none" stroke="currentColor" stroke-width="1.5"/></symbol>
  <symbol id="i-alert" viewBox="0 0 20 20"><path d="M10 5.5v5.5M10 14.2v.3" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
  <symbol id="i-check" viewBox="0 0 20 20"><path d="m4.5 10.5 3.5 3.5 7.5-8" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></symbol>
  <symbol id="i-plus" viewBox="0 0 20 20"><path d="M10 4v12M4 10h12" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></symbol>
  <symbol id="i-minus" viewBox="0 0 20 20"><path d="M4 10h12" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></symbol>
</svg>'''


def btn_max(cls="btn btn--ghost", label="Написать в MAX"):
    return f'<a class="{cls}" href="{MAX}" target="_blank" rel="noopener" data-contact="max"><svg class="btn__ic" aria-hidden="true"><use href="#i-chat"/></svg>{label}</a>'


def head(title, desc, canonical, ld, preload="", robots=""):
    rob = f'\n  <meta name="robots" content="{robots}">' if robots else ""
    return f'''<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}">
  <meta name="theme-color" content="#1C2124">
  <link rel="canonical" href="{canonical}">{rob}
  <link rel="icon" href="/favicon.ico" sizes="any">
  <link rel="icon" href="/assets/img/favicon-120.png" type="image/png" sizes="120x120">
  <link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="ru_RU">
  <meta property="og:site_name" content="Вектор климата">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{DOMAIN}/assets/img/og.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Golos+Text:wght@400;500;600;700&display=swap" rel="stylesheet">
  {preload}<link rel="stylesheet" href="/assets/css/style.css?v={V}">
  <script>document.documentElement.classList.add('js')</script>
  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
  <script src="/assets/js/metrika.js?v={V}" async></script>
</head>'''


NAV = [("/#services", "Услуги и цены"), ("/#works", "Работы"), ("/#reviews", "Отзывы"), ("/#faq", "Вопросы"), ("/#contacts", "Контакты")]


def header(home, calc="#raschet"):
    pre = "" if home else "/"
    links = "".join(f'<a class="nav__link" href="{h if not home else h[1:]}">{t}</a>' for h, t in NAV)
    mlinks = "".join(f'<li><a class="menu__link" href="{h if not home else h[1:]}">{t}</a></li>' for h, t in NAV)
    return f'''<a class="skip" href="#main">Перейти к содержанию</a>
{ICONS}
<header class="hdr" id="hdr">
  <div class="hdr__in">
    <a class="brand" href="/" aria-label="Вектор климата — на главную"><svg class="brand__mark" aria-hidden="true"><use href="#i-logo"/></svg><span class="brand__name">Вектор климата</span></a>
    <nav class="nav" aria-label="Основная навигация">{links}</nav>
    <div class="hdr__contact">
      <a class="hdr__phone" href="tel:{PHONE}" data-contact="phone">{PHONE_TXT}</a>
      <span class="hdr__hours" data-contact="hours">{HOURS}</span>
    </div>
    <a class="btn btn--accent btn--sm hdr__cta" href="{calc}" data-goal="cta_calc">Рассчитать стоимость</a>
    <button class="burger" type="button" aria-label="Открыть меню" aria-expanded="false" aria-controls="menu"><span></span><span></span></button>
  </div>
</header>
<div class="menu" id="menu" aria-label="Меню">
  <ul class="menu__list">{mlinks}</ul>
  <div class="menu__foot">
    <a class="menu__phone" href="tel:{PHONE}" data-contact="phone">{PHONE_TXT}</a>
    <span class="menu__hours" data-contact="hours">{HOURS}</span>
    <a class="btn btn--accent btn--block" href="{calc}" data-goal="cta_calc">Рассчитать стоимость</a>
    {btn_max("btn btn--ghost btn--block")}
  </div>
</div>'''


def footer():
    svc = "".join(f'<li><a href="/uslugi/{s["slug"]}/">{e(s["nav"])}</a></li>' for s in SERVICES)
    return f'''<footer class="ftr">
  <div class="wrap ftr__grid">
    <div class="ftr__brand">
      <a class="brand brand--light" href="/"><svg class="brand__mark" aria-hidden="true"><use href="#i-logo"/></svg><span class="brand__name">Вектор климата</span></a>
      <p>Вентиляция частных и загородных домов. {AREA}.</p>
    </div>
    <nav class="ftr__col" aria-label="Услуги"><h2 class="ftr__h">Услуги</h2><ul>{svc}</ul></nav>
    <div class="ftr__col">
      <h2 class="ftr__h">Связаться</h2>
      <ul>
        <li><a href="tel:{PHONE}" data-contact="phone">{PHONE_TXT}</a></li>
        <li><span data-contact="hours">{HOURS}</span></li>
        <li><a href="{MAX}" target="_blank" rel="noopener" data-contact="max">Написать в MAX</a></li>
        <li><a href="{AVITO}" target="_blank" rel="noopener" data-contact="avito">Профиль на Авито</a></li>
        <li><a href="{YA_REVIEW}" target="_blank" rel="noopener" data-goal="review">Оставить отзыв</a></li>
      </ul>
    </div>
  </div>
  <div class="wrap ftr__base">
    <span>© <span data-year>2026</span> Вектор климата, векторклимата.рф</span>
    <a href="/privacy.html">Политика конфиденциальности</a>
  </div>
</footer>'''


def dock(calc="#raschet"):
    return f'''<div class="dock" id="dock" aria-label="Быстрая связь">
  <a class="dock__btn" href="tel:{PHONE}" data-contact="phone-action"><svg aria-hidden="true"><use href="#i-phone"/></svg>Позвонить</a>
  <a class="dock__btn" href="{MAX}" target="_blank" rel="noopener" data-contact="max"><svg aria-hidden="true"><use href="#i-chat"/></svg>MAX</a>
  <a class="dock__btn dock__btn--accent" href="{calc}" data-goal="cta_calc">Расчёт</a>
</div>'''


def scripts():
    return f'''<script src="/assets/js/config.js?v={V}"></script>
<script src="/assets/js/main.js?v={V}" defer></script>'''


def lead_form(preselect=""):
    """Квиз из 4 шагов с заявкой. Один и тот же на главной и страницах услуг."""
    def note(c):
        if c["price"]:
            return "от " + fmt(c["price"]) + " ₽"
        return "подскажем, что подойдёт" if c["id"] == "consult" else "стоимость после осмотра"
    opts = "".join(
        f'''<label class="opt"><input type="radio" name="service" value="{c["id"]}"{" checked" if c["id"] == preselect else ""} required>
          <span class="opt__body"><span class="opt__name">{e(c["name"])}</span><span class="opt__price">{note(c)}</span></span></label>'''
        for c in CALC["services"])
    stages = "".join(
        f'''<label class="opt opt--row"><input type="radio" name="stage" value="{e(x)}" required>
          <span class="opt__body"><span class="opt__name">{e(x)}</span></span></label>''' for x in STAGES)
    return f'''<section class="calc" id="raschet" aria-labelledby="calc-title">
  <div class="wrap calc__grid">
    <div class="calc__intro">
      <p class="eyebrow">Расчёт стоимости</p>
      <h2 class="h2" id="calc-title">Рассчитаем стоимость вентиляции для&nbsp;вашего дома</h2>
      <p class="lead">Ответьте на несколько простых вопросов, чтобы мы могли оценить вашу задачу. Ильяс перезвонит в рабочее время, уточнит детали и назовёт ориентир цены.</p>
      <ul class="calc__facts">
        <li><b>4 коротких шага</b> — меньше минуты.</li>
        <li><b>Точную стоимость называем после осмотра</b>, до начала работ. Цены «от» — за простой монтаж без лесов.</li>
        <li><b>Фото ускоряет расчёт:</b> крыша, труба или стена, где нужен выход. Можно прикрепить на последнем шаге.</li>
        <li><b>Не хотите форму?</b> <a href="tel:{PHONE}" data-contact="phone-action">Позвоните</a> или <a href="{MAX}" target="_blank" rel="noopener" data-contact="max">напишите в MAX</a>.</li>
      </ul>
    </div>

    <div class="calc__box">
      <form class="calc__form" id="lead-form" novalidate data-calc>
        <div class="calc__top"><span class="calc__count" data-count>Шаг 1 из 4</span></div>
        <ol class="calc__progress" aria-hidden="true"><li class="is-on">Задача</li><li>Дом</li><li>Адрес</li><li>Контакты</li></ol>

        <fieldset class="calc__step is-on" data-step="1">
          <legend class="calc__q">Что вас интересует?</legend>
          <div class="opts">{opts}</div>
          <p class="calc__err" data-err="service" hidden>Выберите вариант, чтобы продолжить</p>
        </fieldset>

        <fieldset class="calc__step" data-step="2" hidden>
          <legend class="calc__q">На каком этапе находится дом?</legend>
          <div class="opts opts--one">{stages}</div>
          <p class="calc__err" data-err="stage" hidden>Выберите вариант, чтобы продолжить</p>
        </fieldset>

        <fieldset class="calc__step" data-step="3" hidden>
          <legend class="calc__q">Где находится объект?</legend>
          <label class="fld"><span class="calc__label">Город или посёлок</span>
            <input class="field ym-disable-keys" type="text" name="city" maxlength="80" autocomplete="address-level2" placeholder="Например: Берёзовский"></label>
          <p class="calc__hint">Выезжаем по Екатеринбургу и до 200 км по Свердловской области.</p>
          <label class="fld"><span class="calc__label">Коротко о задаче <small>необязательно</small></span>
            <textarea class="field ym-disable-keys" id="f-comment" name="comment" rows="3" maxlength="1000" placeholder="Например: баня 4×5, нужна вытяжка из парилки"></textarea></label>
        </fieldset>

        <fieldset class="calc__step" data-step="4" hidden>
          <legend class="calc__q">Как с вами связаться?</legend>
          <div class="fields">
            <label class="fld"><span class="calc__label">Телефон <i>*</i></span>
              <input class="field ym-disable-keys ym-hide-content" type="tel" name="phone" autocomplete="tel" inputmode="tel" placeholder="+7 (___) ___-__-__" required data-phone>
              <span class="fld__err" hidden>Проверьте номер: нужно 10 цифр после +7</span></label>
            <label class="fld"><span class="calc__label">Имя</span>
              <input class="field ym-disable-keys ym-hide-content" type="text" name="name" autocomplete="given-name" maxlength="60" placeholder="Как к вам обращаться"></label>
          </div>
          <div class="upload" data-upload>
            <label class="upload__btn"><input type="file" name="photos" accept="image/*" multiple data-files><svg aria-hidden="true"><use href="#i-camera"/></svg><span>Прикрепить фото объекта</span><small>до 5 фото, необязательно</small></label>
            <ul class="upload__list" data-file-list></ul>
            <p class="calc__err" data-err="files" hidden></p>
          </div>
          <label class="consent"><input type="checkbox" name="consent" value="1" required><span>Согласен на обработку персональных данных по <a href="/privacy.html" target="_blank">политике конфиденциальности</a></span></label>
          <p class="calc__err" data-err="consent" hidden>Нужно согласие, чтобы отправить заявку</p>
          <input class="hp" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
        </fieldset>

        <div class="calc__nav">
          <button class="btn btn--line" type="button" data-back hidden><svg class="btn__ic" aria-hidden="true"><use href="#i-left"/></svg>Назад</button>
          <button class="btn btn--accent" type="button" data-next>Дальше<svg class="btn__ic" aria-hidden="true"><use href="#i-arrow"/></svg></button>
          <button class="btn btn--accent" type="submit" data-submit hidden>Получить расчёт</button>
        </div>
        <p class="calc__status" data-status role="status" hidden></p>
      </form>

      <div class="calc__done" data-done hidden tabindex="-1">
        <span class="calc__done-ic"><svg aria-hidden="true"><use href="#i-check"/></svg></span>
        <h3 class="h3" data-done-title>Заявка отправлена</h3>
        <p data-done-text>Ильяс перезвонит в рабочее время: {HOURS}, уточнит детали и назовёт ориентир стоимости. Если срочно — позвоните сами.</p>
        <div class="calc__done-actions" data-done-actions>
          <a class="btn btn--ink" href="tel:{PHONE}" data-contact="phone-action"><svg class="btn__ic" aria-hidden="true"><use href="#i-phone"/></svg>{PHONE_TXT}</a>
        </div>
      </div>
    </div>
  </div>
  <script type="application/json" id="calc-data">{json.dumps(CALC, ensure_ascii=False)}</script>
</section>'''


LIGHTBOX = '''<dialog class="lb" id="lightbox" aria-label="Просмотр фотографии">
  <div class="lb__top"><span data-lb-count></span><button class="icon-btn" type="button" data-lb-close aria-label="Закрыть"><svg aria-hidden="true"><use href="#i-close"/></svg></button></div>
  <div class="lb__stage"><img src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" alt="" data-lb-img></div>
  <div class="lb__bottom"><span data-lb-caption></span><div class="lb__nav"><button class="icon-btn" type="button" data-lb-prev aria-label="Предыдущее фото"><svg aria-hidden="true"><use href="#i-left"/></svg></button><button class="icon-btn" type="button" data-lb-next aria-label="Следующее фото"><svg aria-hidden="true"><use href="#i-right"/></svg></button></div></div>
</dialog>'''


def faq_html(items, title="Частые вопросы"):
    qa = "\n".join(f'''<details class="qa"><summary>{e(q)}<span class="qa__ic" aria-hidden="true"></span></summary><div class="qa__a"><p>{a}</p></div></details>''' for q, a in items)
    return f'''<section class="sec faq" id="faq" aria-labelledby="faq-title">
  <div class="wrap faq__grid">
    <div><p class="eyebrow">Вопросы</p><h2 class="h2" id="faq-title">{title}</h2></div>
    <div class="faq__list">{qa}</div>
  </div>
</section>'''


# ---------------------------------------------------------------- главная
WORKS = [
  ("casing-forest", 960, 1280, "Кожух вентшахты с жалюзийным оголовком на плоской кровле дома в сосновом лесу", "Кожух вентшахты, жалюзийный оголовок", "Плоская кровля"),
  ("turbo-deflectors", 768, 1024, "Турбодефлекторы и колпак на кирпичных вентшахтах плоской кровли", "Турбодефлекторы и колпак на шахтах", "Плоская кровля"),
  ("shingle-vents", 1280, 720, "Два вентиляционных выхода с вентиляторами и аэратор на гибкой черепице", "Вентвыходы с вентиляторами, аэратор", "Гибкая черепица"),
  ("chimney-casing", 960, 1280, "Кожух дымохода с зонтом из нержавеющей стали на кровле зимой", "Кожух трубы с зонтом", "Зимний монтаж"),
  ("metal-tile-vent", 960, 1280, "Вентиляционный выход с проходным элементом на металлочерепице во время монтажа", "Вентвыход с проходным элементом", "Металлочерепица"),
  ("shingle-winter", 720, 1280, "Вентиляционный выход и аэратор на гибкой черепице зимой", "Вентвыход и аэратор", "Гибкая черепица, зима"),
]


def reviews_json():
    src = open(os.path.join(ROOT, "assets/js/config.js"), encoding="utf-8").read()
    start = src.index("reviews: [") + len("reviews: ")
    block = src[start: src.index("\n  ],", start) + 4]
    return json.loads(re.sub(r",\s*\]$", "]", block.strip()))


def index():
    min_price = min(s["price"] for s in SERVICES if s.get("price"))

    ld = {"@context": "https://schema.org", "@type": "HomeAndConstructionBusiness", "name": "Вектор климата",
          "url": DOMAIN + "/", "image": DOMAIN + "/assets/img/og.jpg",
          "description": "Вентиляция частных домов: вентиляционные выходы на кровлю, приточные клапаны КИВ-125, турбодефлекторы, кожухи для дымоходов.",
          "telephone": "+7 963 855-50-08", "areaServed": "Свердловская область", "openingHours": "Mo-Fr 08:00-18:00",
          "priceRange": f"от {min_price} ₽", "sameAs": [AVITO]}

    probs = "".join(f'''<li class="prob">
        <p class="prob__q">{e(q)}</p>
        <p class="prob__a">{e(a)}</p>
        <div class="prob__links"><a class="link" href="/uslugi/{slug}/">Подробнее</a><a class="link link--accent" href="#raschet" data-calc-pick="{slug}" data-goal="cta_calc">Рассчитать</a></div>
      </li>''' for q, a, slug in PROBLEMS)

    rows = []
    for i, s in enumerate(SERVICES):
        if s["photo"]:
            n, w, h, alt = s["photo"]
            media = pic(n, "(max-width: 760px) 96px, 160px", w, h, alt, widths=(480,))
        else:
            media = '<img src="/assets/img/kiv-125.svg" width="960" height="1280" alt="Схема приточного клапана КИВ-125 в разрезе стены" loading="lazy">'
        price = f'<b>от {fmt(s["price"])} ₽</b><small>{s["per"]}</small>' if s.get("price") else '<b>по расчёту</b><small>после осмотра</small>'
        rows.append(f'''<li class="svc">
        <a class="svc__media" href="/uslugi/{s["slug"]}/" tabindex="-1" aria-hidden="true">{media}</a>
        <div class="svc__body">
          <h3 class="svc__name"><a href="/uslugi/{s["slug"]}/">{e(s["nav"])}</a></h3>
          <p class="svc__text">{e(s["card"])}</p>
        </div>
        <p class="svc__price">{price}</p>
        <a class="btn btn--line btn--sm svc__cta" href="#raschet" data-calc-pick="{s["slug"]}" data-goal="cta_calc">Рассчитать</a>
      </li>''')
    rows = "".join(rows)

    works = []
    for i, (n, w, h, alt, what, where) in enumerate(WORKS):
        big = n + "-" + str(max(x for x in (1280, 960, 800, 768, 720, 480) if os.path.exists(os.path.join(ROOT, f"assets/img/{n}-{x}.webp"))))
        works.append(f'''<figure class="work work--{i + 1}">
        <button class="work__btn" type="button" data-full="/assets/img/{big}.webp" data-caption="{e(what)} · {e(where)}" aria-label="Открыть фото: {e(what)}">
          {pic(n, "(max-width: 760px) 92vw, 40vw", w, h, alt, widths=(480, 800, 960, 768, 1280))}
        </button>
        <figcaption><b>{e(what)}</b><span>{e(where)}</span></figcaption>
      </figure>''')
    works = "".join(works)

    case_items = [("attic-grille", "Решётка в потолке", "Воздух забирается из помещения через аккуратную решётку."),
                  ("attic-duct", "Канал через чердак", "Труба идёт по холодному чердаку к кровле."),
                  ("snow-vent", "Выход на кровле", "Вентвыход выводит воздух наружу над крышей.")]
    case = "".join(f'''<figure class="case__item">
          <button class="work__btn" type="button" data-full="/assets/img/{n}-960.webp" data-caption="{e(t)}" aria-label="Открыть фото: {e(t)}">{pic(n, "(max-width: 760px) 80vw, 30vw", 960, 1280, t + " — вытяжка частного дома через чердак", widths=(480, 800, 960))}</button>
          <figcaption><span class="case__n">0{k + 1}</span><b>{e(t)}</b><span>{e(d)}</span></figcaption>
        </figure>''' for k, (n, t, d) in enumerate(case_items))

    faq = [
        ("Сколько стоит?", f"Цены «от» за простой монтаж без лесов: вентвыход на кровлю — от 4 750 ₽, приточный клапан КИВ-125 — от 4 999 ₽, турбодефлектор — от 5 750 ₽, кожух на трубу — от 5 999 ₽. Вентиляцию дома, котельной и вытяжку считаем после осмотра. Ориентир назовём по фото. <a class=\"link\" href=\"#raschet\">Рассчитать стоимость</a>"),
        ("Как быстрее получить расчёт?", "Пришлите фото крыши, трубы или стены через форму расчёта или в MAX и опишите задачу. По фото назовём ориентир, точную цену — после осмотра."),
        ("Работаете с квартирами?", "Нет. Только частные и загородные дома, бани и котельные."),
        ("Куда выезжаете?", "Екатеринбург и до 200 км по Свердловской области."),
        ("Зачем дому вентиляционный выход на кровле?", "Чтобы влажный воздух, запахи и газы из стояка уходили наружу, а не на чердак или под кровлю. Без правильного выхода там скапливается конденсат: страдают утеплитель, стропила и отделка."),
        ("Подойдёт ли выход к моей кровле?", "Проходные элементы бывают под гибкую черепицу, металлочерепицу, профнастил, фальц и плоскую кровлю. Подбираем под профиль и цвет покрытия."),
        ("Чем турбодефлектор отличается от обычного дефлектора?", "Турбодефлектор вращается от ветра и создаёт разрежение в канале, поэтому тяга сильнее. Обычный дефлектор неподвижен: он защищает канал от осадков и помогает тяге за счёт формы."),
        ("Зачем нужен приточный клапан КИВ-125?", "Пластиковые окна почти не пропускают воздух, поэтому в комнате душно, а на стёклах конденсат. Клапан в стене даёт постоянный приток свежего воздуха без открытой форточки, фильтр задерживает пыль. Поток регулируется оголовком."),
        ("Работаете ли вы зимой?", "Да, среди наших объектов есть смонтированные зимой. Условия и сроки обсуждаем после осмотра кровли."),
    ]
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in faq]}

    preload = '<link rel="preload" as="image" type="image/webp" href="/assets/img/casing-forest-800.webp" imagesrcset="/assets/img/casing-forest-480.webp 480w, /assets/img/casing-forest-800.webp 800w, /assets/img/casing-forest-960.webp 960w" imagesizes="(max-width: 900px) 100vw, 42vw">\n  '

    return f'''{head("Вентиляция частного дома в Екатеринбурге и области — Вектор климата",
                "Вентиляция частных домов в Екатеринбурге и до 200 км: вентвыходы на кровлю от 4 750 ₽, приточные клапаны КИВ-125, турбодефлекторы, кожухи для дымоходов. Расчёт по фото, монтаж.",
                DOMAIN + "/", [ld, faq_ld], preload)}
<body class="home">
{header(True)}
<main id="main">

<section class="hero" id="top" aria-labelledby="hero-title">
  <div class="wrap hero__grid">
    <div class="hero__text">
      <p class="eyebrow">Только частные и загородные дома · {AREA}</p>
      <h1 class="hero__title" id="hero-title">Вентиляция частных домов под&nbsp;ключ</h1>
      <p class="hero__lead">Подберём решение для вашего дома, рассчитаем стоимость и&nbsp;выполним монтаж с&nbsp;учётом особенностей объекта.</p>
      <div class="hero__cta">
        <a class="btn btn--accent btn--lg" href="#raschet" data-goal="cta_calc">Получить расчёт стоимости<svg class="btn__ic" aria-hidden="true"><use href="#i-arrow"/></svg></a>
        <a class="btn btn--line btn--lg" href="#works" data-goal="cta_works">Посмотреть наши работы</a>
      </div>
      <ul class="proof">
        <li>Цены от {fmt(min_price)} ₽</li>
        <li><a href="tel:{PHONE}" data-contact="phone">{PHONE_TXT}</a> <span class="proof__muted" data-contact="hours">{HOURS}</span></li>
      </ul>
    </div>
    <figure class="hero__media">
      {pic("casing-forest", "(max-width: 900px) 100vw, 42vw", 960, 1280, "Кожух вентиляционной шахты с жалюзийным оголовком на плоской кровле дома в сосновом лесу", lazy=False, eager_hi=True)}
      <figcaption class="tag"><span class="tag__k">Наш объект</span><span>Кожух вентшахты с жалюзийным оголовком, плоская кровля</span></figcaption>
    </figure>
  </div>
</section>

<section class="sec probs" id="problems" aria-labelledby="probs-title">
  <div class="wrap">
    <div class="sec__head">
      <p class="eyebrow">С чем обращаются</p>
      <h2 class="h2" id="probs-title">Что беспокоит в&nbsp;доме?</h2>
      <p class="lead">Найдите свою ситуацию — покажем, как это решается и сколько стоит.</p>
    </div>
    <ul class="probs__grid">{probs}</ul>
  </div>
</section>

<section class="sec svcs" id="services" aria-labelledby="svcs-title">
  <div class="wrap">
    <div class="sec__head sec__head--row">
      <div><p class="eyebrow">Услуги и цены</p><h2 class="h2" id="svcs-title">Прозрачные цены без&nbsp;сюрпризов</h2></div>
      <p class="lead">Цена «от» — за простой монтаж без лесов. Точную стоимость назовём после осмотра, до начала работ.</p>
    </div>
    <ul class="svcs__list">{rows}</ul>
    <div class="factors">
      <h3 class="factors__h">От чего зависит итоговая цена</h3>
      <ul class="factors__list">
        <li><b>Доступ и высота.</b> Цена «от» — за простой монтаж без лесов.</li>
        <li><b>Покрытие и стена.</b> Тип кровли, материал и толщина стены.</li>
        <li><b>Количество.</b> Сколько выходов, клапанов или шахт нужно сделать.</li>
        <li><b>Материал и размер.</b> Диаметр, сечение шахты, оголовок или зонт.</li>
      </ul>
      <p class="factors__note">Ориентир назовём по фото, точную стоимость — после осмотра, до начала работ.</p>
    </div>
  </div>
</section>

<section class="sec sec--dark works" id="works" aria-labelledby="works-title">
  <div class="wrap">
    <div class="sec__head sec__head--row">
      <div><p class="eyebrow">Наши объекты</p><h2 class="h2" id="works-title">Работы, которые видно с&nbsp;улицы</h2></div>
      <p class="lead">Только фотографии с наших объектов — летом и зимой, на скатной и плоской кровле.</p>
    </div>
    <div class="works__grid">{works}</div>

    <div class="case">
      <div class="case__head">
        <h3 class="h3">Вытяжка через чердак: из чего она состоит</h3>
        <p>Что вы увидите в доме, на чердаке и на крыше, если выводить вытяжку через кровлю.</p>
      </div>
      <div class="case__row">{case}</div>
    </div>
    <a class="link link--light works__more" href="{AVITO}" target="_blank" rel="noopener" data-contact="avito">Больше объектов в профиле на Авито<svg aria-hidden="true"><use href="#i-out"/></svg></a>
  </div>
</section>

<section class="sec process" id="process" aria-labelledby="process-title">
  <div class="wrap">
    <div class="sec__head"><p class="eyebrow">Как мы работаем</p><h2 class="h2" id="process-title">Сначала разбираемся, потом считаем, потом&nbsp;монтаж</h2></div>
    <ol class="steps steps--5">
      <li class="step"><span class="step__n">01</span><h3 class="h3">Заявка</h3><p>Через форму расчёта, по телефону или в MAX. Рассказываете, что нужно или что беспокоит.</p></li>
      <li class="step"><span class="step__n">02</span><h3 class="h3">Ориентир по фото</h3><p>По фото крыши, трубы или стены называем примерную стоимость и что подойдёт дому.</p></li>
      <li class="step"><span class="step__n">03</span><h3 class="h3">Осмотр и замер</h3><p>Смотрим кровлю, стены и каналы, проверяем тягу, делаем замеры.</p></li>
      <li class="step"><span class="step__n">04</span><h3 class="h3">Расчёт до работ</h3><p>Называем точную стоимость до начала работ. Только то, что нужно.</p></li>
      <li class="step"><span class="step__n">05</span><h3 class="h3">Монтаж и проверка</h3><p>Монтируем, проверяем тягу, убираем за собой и объясняем, как пользоваться.</p></li>
    </ol>
  </div>
</section>

<section class="sec alt" aria-labelledby="alt-title">
  <div class="wrap alt__box">
    <div class="alt__text">
      <h2 class="h3" id="alt-title">Не знаете, что именно вам нужно?</h2>
      <p>Отправьте фотографию объекта — поможем разобраться. Крыша, труба, стена или помещение: по фото подскажем решение и ориентир цены.</p>
    </div>
    <div class="alt__cta">
      {btn_max("btn btn--ink", "Отправить фото в MAX")}
      <a class="btn btn--line" href="#raschet" data-calc-pick="consult" data-goal="cta_calc">Прикрепить фото к заявке</a>
    </div>
  </div>
</section>

<section class="sec reviews" id="reviews" aria-labelledby="reviews-title">
  <div class="wrap">
    <div class="sec__head sec__head--row">
      <div><p class="eyebrow">Отзывы</p><h2 class="h2" id="reviews-title">Отзывы наших клиентов</h2></div>
      <div class="reviews__side"><p class="lead">Мнения заказчиков о выполненных работах. Перенесены из профиля на Авито без редактуры.</p><a class="btn btn--ink btn--sm" href="{YA_REVIEW}" target="_blank" rel="noopener" data-goal="review"><svg class="btn__ic" aria-hidden="true"><use href="#i-star"/></svg>Оставить отзыв на Яндекс Картах</a><a class="link" href="{AVITO}" target="_blank" rel="noopener" data-contact="avito">Все отзывы на Авито<svg aria-hidden="true"><use href="#i-out"/></svg></a></div>
    </div>
    <div class="rv" data-carousel>
      <div class="rv__track" data-reviews tabindex="0" aria-label="Отзывы клиентов, прокрутите вбок"></div>
      <div class="rv__ctrl"><button class="icon-btn icon-btn--line" type="button" data-prev aria-label="Предыдущие отзывы"><svg aria-hidden="true"><use href="#i-left"/></svg></button><button class="icon-btn icon-btn--line" type="button" data-next aria-label="Следующие отзывы"><svg aria-hidden="true"><use href="#i-right"/></svg></button></div>
    </div>
    <template id="review-tpl"><article class="rv__card"><span class="rv__stars" role="img" aria-label="Оценка 5 из 5"><svg><use href="#i-star"/></svg><svg><use href="#i-star"/></svg><svg><use href="#i-star"/></svg><svg><use href="#i-star"/></svg><svg><use href="#i-star"/></svg></span><p class="rv__text"></p><footer class="rv__who"><b class="rv__name"></b><small class="rv__meta"></small></footer></article></template>
  </div>
</section>

{lead_form()}

{faq_html(faq)}

<section class="sec contacts" id="contacts" aria-labelledby="contacts-title">
  <div class="wrap contacts__grid">
    <div>
      <p class="eyebrow">Контакты</p>
      <h2 class="h2" id="contacts-title">Обсудим ваш дом</h2>
      <p class="lead">Ильяс ответит, уточнит детали и назовёт ориентир. Можно сразу прислать фото в MAX.</p>
    </div>
    <div class="contacts__list">
      <div class="ct"><span class="ct__k">Телефон</span><a class="ct__v ct__v--big" href="tel:{PHONE}" data-contact="phone">{PHONE_TXT}</a><span class="ct__n">Ильяс, <span data-contact="hours">{HOURS}</span></span></div>
      <div class="ct"><span class="ct__k">Мессенджер</span>{btn_max("btn btn--ink")}<span class="ct__n">Откроется чат с Ильясом</span></div>
      <div class="ct"><span class="ct__k">Зона выезда</span><span class="ct__v">{AREA}</span><span class="ct__n">Только частные и загородные дома</span></div>
    </div>
  </div>
</section>
</main>
{footer()}
{dock()}
{LIGHTBOX}
{scripts()}
</body>
</html>
'''


# ---------------------------------------------------------------- страницы услуг
def service_page(s):
    url = f"{DOMAIN}/uslugi/{s['slug']}/"
    offer = ({"offers": {"@type": "Offer", "priceCurrency": "RUB", "priceSpecification": {"@type": "PriceSpecification", "minPrice": s["price"], "priceCurrency": "RUB"}}} if s.get("price") else {})
    ld = [
      {"@context": "https://schema.org", "@type": "Service", "name": s["h1"], "description": s["desc"],
       "areaServed": "Свердловская область", "url": url, **offer,
       "provider": {"@type": "HomeAndConstructionBusiness", "name": "Вектор климата", "url": DOMAIN + "/", "telephone": "+7 963 855-50-08", "openingHours": "Mo-Fr 08:00-18:00"}},
      {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Главная", "item": DOMAIN + "/"},
        {"@type": "ListItem", "position": 2, "name": "Услуги", "item": DOMAIN + "/#services"},
        {"@type": "ListItem", "position": 3, "name": s["h1"], "item": url}]},
      {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in s["faq"]]},
    ]
    title = f'{s["title"]} в Свердловской области — Вектор климата'
    if s["photo"]:
        n, w, h, alt = s["photo"]
        media = pic(n, "(max-width: 900px) 100vw, 40vw", w, h, alt, widths=(480, 800, 960, 768, 1280), lazy=False, eager_hi=True)
        mcls = ""
    else:
        media = '<img src="/assets/img/kiv-125.svg" width="960" height="1280" alt="Схема приточного клапана КИВ-125 в разрезе стены: решётка, утеплённый канал, фильтр, оголовок" fetchpriority="high">'
        mcls = " shero__media--scheme"
    price = (f'<p class="shero__price"><b>от {fmt(s["price"])} ₽</b><span>{s["per"]}, простой монтаж без лесов. Точная цена после осмотра.</span></p>'
             if s.get("price") else '<p class="shero__price"><b>по расчёту</b><span>Стоимость считаем после осмотра и по этапам. Ориентир — по фото.</span></p>')
    when = "".join(f"<li>{e(x)}</li>" for x in s["when"])
    work = "".join(f"<li>{e(x)}</li>" for x in s["work"])
    others = "".join(f'<li><a class="link" href="/uslugi/{o["slug"]}/">{e(o["nav"])}</a></li>' for o in SERVICES if o is not s)
    return f'''{head(title, s["desc"], url, ld)}
<body class="page-svc">
{header(False)}
<main id="main">
<section class="shero">
  <div class="wrap shero__grid">
    <div class="shero__text">
      <nav class="crumbs" aria-label="Навигация"><a href="/">Главная</a><span aria-hidden="true">/</span><a href="/#services">Услуги</a><span aria-hidden="true">/</span><span aria-current="page">{e(s["nav"])}</span></nav>
      <h1 class="shero__title">{e(s["h1"])}</h1>
      <p class="hero__lead">{e(s["lead"])}</p>
      {price}
      <div class="hero__cta">
        <a class="btn btn--accent btn--lg" href="#raschet" data-goal="cta_calc">Получить расчёт стоимости<svg class="btn__ic" aria-hidden="true"><use href="#i-arrow"/></svg></a>
        <a class="btn btn--line btn--lg" href="tel:{PHONE}" data-contact="phone-action"><svg class="btn__ic" aria-hidden="true"><use href="#i-phone"/></svg>{PHONE_TXT}</a>
      </div>
      <p class="shero__spec">{e(s["spec"])}</p>
    </div>
    <figure class="shero__media{mcls}">{media}</figure>
  </div>
</section>

<section class="sec">
  <div class="wrap scols">
    <div class="scol"><p class="eyebrow">Когда это нужно</p><h2 class="h2">Узнаёте свою ситуацию?</h2><ul class="ticks">{when}</ul></div>
    <div class="scol"><p class="eyebrow">Что делаем</p><h2 class="h2">Как проходит работа</h2><ol class="nums">{work}</ol></div>
  </div>
</section>

{lead_form(s["slug"])}

{faq_html([(q, e(a)) for q, a in s["faq"]])}

<section class="sec more">
  <div class="wrap more__grid">
    <h2 class="h3">Другие услуги</h2>
    <ul class="more__list">{others}</ul>
  </div>
</section>
</main>
{footer()}
{dock()}
{scripts()}
</body>
</html>
'''


def privacy():
    url = f"{DOMAIN}/privacy.html"
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": "Политика конфиденциальности", "url": url}
    return f'''{head("Политика конфиденциальности — Вектор климата", "Как сайт векторклимата.рф обрабатывает персональные данные: заявки, фото, cookie и Яндекс Метрика.", url, ld, robots="noindex, follow")}
<body>
{header(False, "/#raschet")}
<main id="main" class="legal">
  <nav class="crumbs" aria-label="Навигация"><a href="/">Главная</a><span aria-hidden="true">/</span><span>Политика конфиденциальности</span></nav>
  <h1>Политика конфиденциальности</h1>
  <h2>1. Кто обрабатывает данные</h2>
  <p>Оператор персональных данных: Шингареев Ильяс Альбертович. Телефон для обращений: <a href="tel:{PHONE}">{PHONE_TXT}</a>, мессенджер <a href="{MAX}" target="_blank" rel="noopener">MAX</a>.</p>
  <h2>2. Какие данные мы получаем</h2>
  <ul>
    <li>номер телефона и имя, если вы его указали;</li>
    <li>сведения о доме и работах из формы расчёта: что интересует, этап строительства дома, населённый пункт, комментарий;</li>
    <li>фотографии, которые вы прикрепили к заявке;</li>
    <li>технические сведения о заявке: страница сайта, рекламный источник перехода (метки utm, yclid), IP-адрес и тип браузера — чтобы защищаться от спама;</li>
    <li>сведения, которые вы сообщили по телефону или в MAX.</li>
  </ul>
  <h2>3. Зачем мы их используем</h2>
  <p>Только чтобы связаться с вами, подготовить расчёт и ответить на вопросы по вентиляции вашего дома. Мы не передаём данные третьим лицам для рекламы и не используем их для рассылок без вашего согласия.</p>
  <h2>4. Где хранятся и кому передаются</h2>
  <p>Заявки и фотографии сохраняются на сервере сайта, который находится в Российской Федерации. Чтобы оператор быстро увидел заявку, она пересылается ему в мессенджер MAX и (или) на его почту в Яндексе. Другим лицам заявки не передаются.</p>
  <h2>5. Файлы cookie и Яндекс Метрика</h2>
  <p>На сайте работает сервис веб-аналитики Яндекс Метрика (ООО «ЯНДЕКС»). Он использует файлы cookie и собирает обезличенные сведения о посещении: страницы, источник перехода, тип устройства, действия на сайте, в том числе запись сеансов (Вебвизор). Телефон и имя, введённые в форму, в запись сеансов не попадают. Эти данные нужны, чтобы понимать, как люди находят сайт и что на нём удобно. Вы можете отключить cookie в настройках браузера, сайт продолжит работать.</p>
  <h2>6. Сколько храним</h2>
  <p>Данные хранятся до достижения целей обработки или до отзыва согласия, после чего удаляются.</p>
  <h2>7. Ваши права</h2>
  <p>Вы можете запросить сведения о своих данных, потребовать их уточнения или удаления, а также отозвать согласие, связавшись с нами по телефону или в MAX из раздела 1.</p>
  <h2>8. Правовое основание</h2>
  <p>Обработка осуществляется на основании согласия субъекта персональных данных в соответствии с Федеральным законом № 152-ФЗ «О персональных данных». Согласие даётся отметкой в форме заявки.</p>
</main>
{footer()}
{dock("/#raschet")}
{scripts()}
</body>
</html>
'''


def notfound():
    """Страница 404: nginx отдаёт её на любой несуществующий адрес (error_page 404 /404.html)."""
    url = f"{DOMAIN}/404.html"
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": "Страница не найдена", "url": url}
    links = "".join(f'<li><a href="/uslugi/{s["slug"]}/">{e(s["nav"])}</a></li>' for s in SERVICES)
    return f'''{head("Страница не найдена — Вектор климата", "Такой страницы нет. Перейдите на главную или выберите услугу.", url, ld, robots="noindex, follow")}
<body>
{header(False, "/#raschet")}
<main id="main" class="legal">
  <p class="eyebrow">Ошибка 404</p>
  <h1>Такой страницы нет</h1>
  <p>Возможно, ссылка устарела или в адресе опечатка. Всё о вентиляции частного дома — на главной, а расчёт стоимости займёт минуту.</p>
  <p style="display:flex;flex-wrap:wrap;gap:12px;margin:24px 0 32px"><a class="btn btn--accent" href="/#raschet" data-goal="cta_calc">Рассчитать стоимость</a><a class="btn btn--line" href="/">На главную</a></p>
  <h2>Услуги</h2>
  <ul>{links}</ul>
  <p>Или позвоните: <a href="tel:{PHONE}">{PHONE_TXT}</a>, Пн–Пт, 8:00–18:00.</p>
</main>
{footer()}
{dock("/#raschet")}
{scripts()}
</body>
</html>
'''


def main():
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(index())
    print("ok index")
    for s in SERVICES:
        d = os.path.join(ROOT, "uslugi", s["slug"])
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(service_page(s))
        print("ok", s["slug"])
    open(os.path.join(ROOT, "privacy.html"), "w", encoding="utf-8").write(privacy())
    print("ok privacy")
    open(os.path.join(ROOT, "404.html"), "w", encoding="utf-8").write(notfound())
    print("ok 404")
    urls = [("/", "1.0")] + [(f"/uslugi/{s['slug']}/", "0.8") for s in SERVICES] + [("/privacy.html", "0.2")]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(f"  <url><loc>{DOMAIN}{u}</loc><priority>{p}</priority></url>\n" for u, p in urls)
    sm += "</urlset>\n"
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write(sm)
    print("ok sitemap")


if __name__ == "__main__":
    main()
