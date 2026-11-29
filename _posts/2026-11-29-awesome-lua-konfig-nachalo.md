---
layout: post
title: "awesome: Lua-конфиг для экстремалов, начало"
description: "Как начать работу с awesome WM на Arch Linux: установка, rc.lua, виджеты и раскладки, сочетания клавиш, проверка конфига и восстановление после ошибки"
date: 2026-11-29 00:00:00 +0300
permalink: /awesome-lua-konfig-nachalo
categories:
  - linux
  - arch linux
  - tiling
tags:
  - arch-linux
  - awesome
  - lua
  - x11
  - window-manager
---
<p><code>awesome WM</code> хранит почти всю логику рабочего стола в файле <code>rc.lua</code> на языке <code>Lua</code>. Это даёт больше свободы, чем текстовые конфиги других менеджеров, но и требует аккуратности: ошибка в сценарии может помешать запуску оболочки. Ниже собраны первые шаги и приёмы, которые помогают начать без сброса системы.</p>

<h2>Установка</h2>

<pre><code>sudo pacman -S awesome lua xterm

# Создать пользовательский конфиг
mkdir -p ~/.config/awesome
cp -r /etc/xdg/awesome/* ~/.config/awesome/

# Проверить синтаксис
lua -e "assert(loadfile(os.getenv('HOME')..'/.config/awesome/rc.lua'))"

# Запуск из консоли
startx /usr/bin/awesome</code></pre>

<p>Копия конфига в домашнем каталоге важна: файлы из <code>/etc/xdg/awesome</code> могут измениться при обновлении пакета. Проверка через <code>lua</code> находит синтаксическую ошибку до запуска сеанса.</p>

<h2>Структура rc.lua</h2>

<pre><code>-- ~/.config/awesome/rc.lua
local awful = require("awful")
local wibox = require("wibox")
local beautiful = require("beautiful")

local modkey = "Mod4"

awful.layout.layouts = {
    awful.layout.suit.tile,
    awful.layout.suit.floating,
    awful.layout.suit.max,
}</code></pre>

<p>Файл начинается с подключения модулей. Объект <code>awful</code> отвечает за окна и клавиши, <code>wibox</code> за панели и виджеты, <code>beautiful</code> за тему. Список раскладок задаёт порядок, в котором они переключаются.</p>

<h2>Сочетания клавиш</h2>

<pre><code>awful.key({ modkey }, "Return",
    function() awful.spawn("xterm") end,
    { description = "терминал", group = "приложения" }),

awful.key({ modkey }, "d",
    function() awful.spawn("dmenu_run") end,
    { description = "запуск программы", group = "приложения" }),

awful.key({ modkey, "Shift" }, "c",
    function() awesome.restart() end,
    { description = "перезапустить", group = "awesome" }),</code></pre>

<p>Клавиши описываются функциями Lua. Третий аргумент с описанием используется в справочном меню <code>modkey + s</code>. Проверьте, что после правки сочетания не конфликтуют с приложениями, запущенными в фоне.</p>

<pre><code># Перезапустить оболочку без выхода
# сочетание modkey + Shift + c

# Проверить конфиг перед перезапуском
lua -e "assert(loadfile(os.getenv('HOME')..'/.config/awesome/rc.lua'))"</code></pre>

<h2>Раскладки</h2>

<pre><code>awful.key({ modkey, "Shift" }, "space",
    function() awful.layout.inc(1) end,
    { description = "следующая раскладка", group = "раскладка" })

awful.key({ modkey }, "n",
    function() awful.client.focus.byidx(1) end,
    { description = "следующее окно", group = "окна" })

awful.key({ modkey, "Shift" }, "n",
    function() awful.client.swap.byidx(1) end,
    { description = "поменять окна местами", group = "окна" })</code></pre>

<p>Раскладка <code>tile</code> подходит для повседневной работы, <code>floating</code> для окон со свободным положением, а <code>max</code> для одного окна на весь экран. Переключайте их по очереди и смотрите, как меняется дерево окон.</p>

<h2>Теги вместо рабочих столов</h2>

<pre><code>awful.tag({ "1", "2", "3", "4" }, s, awful.layout.layouts[1])

awful.key({ modkey }, "1",
    function() awful.tag.viewonly(tags[1][1]) end,
    { description = "показать тег 1", group = "теги" })

awful.key({ modkey, "Shift" }, "1",
    function() awful.client.movetotag(tags[1][1]) end,
    { description = "переместить на тег 1", group = "теги" })</code></pre>

<p>Теги работают как рабочие столы, но к одному окну можно прикрепить несколько тегов. Это удобно, когда программа нужна в разных контекстах. Начните с четырёх тегов и простых клавиш переключения.</p>

<h2>Панель и виджеты</h2>

<pre><code>s.mypanel = awful.wibar({ position = "top", screen = s })

s.mypanel:setup {
    layout = wibox.layout.align.horizontal,
    { -- левая часть
        layout = wibox.layout.fixed.horizontal,
        mylauncher,
        s.mytaglist,
        s.mypromptbox,
    },
    s.mytasklist,
    { -- правая часть
        layout = wibox.layout.fixed.horizontal,
        mytextclock,
        s.mysystray,
    },
}</code></pre>

<p>Панель собирается из виджетов в три части: левую, центральную и правую. Виджеты можно добавлять и удалять, меняя порядок в таблице. Если панель не появилась, проверьте переменную <code>s</code>: код должен выполняться для каждого экрана.</p>

<h2>Правила для приложений</h2>

<pre><code>awful.rules.rules = {
    {
        rule = {},
        properties = {
            border_width = beautiful.border_width,
            focus = awful.client.focus.filter,
            raise = true,
            keys = clientkeys,
        },
    },
    {
        rule = { class = "Gimp" },
        properties = { floating = true },
    },
}</code></pre>

<p>Правила задаются таблицами <code>Lua</code>. Первое правило применяется ко всем окнам, следующие уточняют поведение конкретных программ. Класс окна можно узнать через <code>xprop</code>. Добавляйте правила по одному, чтобы было видно, какое из них сработало.</p>

<h2>Тема оформления</h2>

<pre><code># Каталоги с темами
ls /usr/share/awesome/themes/
ls ~/.config/awesome/themes/ 2&gt;/dev/null

# Подключение темы в rc.lua
# local beautiful = require("beautiful")
# beautiful.init(gears.filesystem.get_themes_dir() .. "xresources/theme.lua")</code></pre>

<p>Тема задаёт цвета рамок, шрифт панели и отступы. Изменение темы не ломает клавиши, поэтому с внешнего вида удобно начать эксперименты с Lua.</p>

<h2>Восстановление после ошибки</h2>

<pre><code># Сохранить копии до правок
cp ~/.config/awesome/rc.lua ~/.config/awesome/rc.lua.bak

# Проверить синтаксис
lua -e "assert(loadfile(os.getenv('HOME')..'/.config/awesome/rc.lua'))"

# Вернуть копию из консоли
cp ~/.config/awesome/rc.lua.bak ~/.config/awesome/rc.lua

# Посмотреть сообщение об ошибке
journalctl --user -b | grep -i awesome | tail -30</code></pre>

<p>Если после перезапуска экран пуст, войдите в консоль через <code>Ctrl+Alt+F3</code> и верните копию файла. Проверка синтаксиса не находит ошибок времени выполнения, поэтому сообщение из журнала тоже стоит прочитать.</p>

<h2>Частые ошибки</h2>

<ul>
 <li>Конфиг не загружается, проверьте синтаксис командой <code>lua</code></li>
 <li>Клавиши не работают, проверьте <code>modkey</code> и конфликт с приложением</li>
 <li>Панель пустая, проверьте виджеты и переменную экрана</li>
 <li>Правило не применяется, сверьте класс окна через <code>xprop</code></li>
 <li>Тема не меняется, проверьте путь к файлу темы</li>
</ul>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://awesomewm.org/doc/api/">Документация awesome WM</a>, модули и виджеты</li>
 <li><a href="https://wiki.archlinux.org/title/Awesome">ArchWiki: awesome</a>, установка и настройка</li>
</ul>

<h2>Заключение</h2>

<p><code>awesome</code> даёт почти полный контроль над рабочим столом через <code>rc.lua</code>. Начните с копии примера, проверьте синтаксис, освойте клавиши и теги, затем добавляйте виджеты. Держите резервную копию конфига рядом: это позволит экспериментировать без риска остаться без графического сеанса.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/bspwm-dvoichnyy-tayling">Статья про bspwm</a></small></p>
