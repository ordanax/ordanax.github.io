---
layout: post
title: "Openbox: лёгкий и настраиваемый оконный менеджер"
description: "Как настроить Openbox на Arch Linux: файлы rc.xml и menu.xml, сочетания клавиш, меню приложений, темы оформления, автозапуск и работа с tint2"
date: 2026-11-29 21:41:38 +0300
permalink: /openbox-legkiy-i-nastraivaemyy
categories:
  - linux
  - arch linux
  - tiling
tags:
  - arch-linux
  - openbox
  - x11
  - window-manager
  - config
---
<p>Openbox остаётся одним из самых лёгких оконных менеджеров для X11. Он не навязывает стиль панели и меню, поэтому подходит для старых компьютеров и минимальных сборок. Ниже разобраны основные файлы настроек и приёмы, которые позволяют собрать удобный рабочий стол без лишних служб.</p>

<h2>Установка и первый запуск</h2>

<pre><code>sudo pacman -S openbox obconf tint2 dmenu xterm

# Создать пользовательские файлы конфига
mkdir -p ~/.config/openbox
cp /etc/xdg/openbox/rc.xml ~/.config/openbox/rc.xml
cp /etc/xdg/openbox/menu.xml ~/.config/openbox/menu.xml

# Проверить конфиг перед запуском
openbox --config-file ~/.config/openbox/rc.xml --check

# Запуск из консоли
startx /usr/bin/openbox-session</code></pre>

<p>Пользовательские файлы важны: файлы из <code>/etc/xdg/openbox</code> могут измениться после обновления пакета. Проверка конфига показывает ошибку до запуска сеанса, когда ещё можно спокойно исправить файл.</p>

<h2>Структура настроек</h2>

<ul>
 <li><code>rc.xml</code>, клавиши, поведение окон и рабочие столы</li>
 <li><code>menu.xml</code>, меню приложений по правой кнопке мыши</li>
 <li><code>autostart</code>, команды, которые выполняются при входе</li>
 <li><code>environment</code>, переменные окружения сеанса</li>
</ul>

<p>Все файлы лежат в каталоге <code>~/.config/openbox</code>. Редактируйте их текстовым редактором, а простейшие изменения можно делать через <code>obconf</code>.</p>

<h2>Сочетания клавиш</h2>

<pre><code>&lt;!-- ~/.config/openbox/rc.xml --&gt;
&lt;keybind key="A-Return"&gt;
  &lt;action name="Execute"&gt;
    &lt;command&gt;xterm&lt;/command&gt;
  &lt;/action&gt;
&lt;/keybind&gt;

&lt;keybind key="A-d"&gt;
  &lt;action name="Execute"&gt;
    &lt;command&gt;dmenu_run&lt;/command&gt;
  &lt;/action&gt;
&lt;/keybind&gt;

&lt;keybind key="W-Shift-c"&gt;
  &lt;action name="Reconfigure"&gt;&lt;/action&gt;
&lt;/keybind&gt;</code></pre>

<p>Обозначение <code>A</code> означает <code>Alt</code>, <code>W</code> клавишу с логотипом, <code>C</code> <code>Control</code>. Команда <code>Reconfigure</code> перечитывает настройки без выхода из сеанса. Если сочетание не сработало, проверьте, не занято ли оно приложением или другой системной комбинацией.</p>

<pre><code>&lt;keybind key="A-F10"&gt;
  &lt;action name="MaximizeFull"&gt;&lt;/action&gt;
&lt;/keybind&gt;

&lt;keybind key="A-F11"&gt;
  &lt;action name="ToggleFullscreen"&gt;&lt;/action&gt;
&lt;/keybind&gt;

&lt;keybind key="A-Left"&gt;
  &lt;action name="MoveResizeTo"&gt;
    &lt;x&gt;-2&lt;/x&gt;
  &lt;/action&gt;
&lt;/keybind&gt;</code></pre>

<p>Действия в <code>rc.xml</code> пишутся с точными именами из документации. Если после правки Openbox не стартует, верните предыдущую копию файла и проверьте синтаксис командой <code>openbox --check</code>.</p>

<h2>Рабочие столы</h2>

<pre><code>&lt;desktops&gt;
  &lt;desktop name="Один"/&gt;
  &lt;desktop name="Два"/&gt;
  &lt;desktop name="Три"/&gt;
  &lt;desktop name="Четыре"/&gt;
&lt;/desktops&gt;</code></pre>

<p>Имена столов видны в панели, если она поддерживает эту возможность. Добавляйте столы по мере необходимости: слишком много пустых рабочих столов усложняют навигацию.</p>

<h2>Меню приложений</h2>

<pre><code>&lt;?xml version="1.0" encoding="UTF-8"?&gt;
&lt;openbox_menu xmlns="http://openbox.org/3.4/menu"&gt;
  &lt;menu id="root-menu" label="Openbox"&gt;
    &lt;item label="Терминал"&gt;
      &lt;action name="Execute"&gt;&lt;command&gt;xterm&lt;/command&gt;&lt;/action&gt;
    &lt;/item&gt;
    &lt;item label="Браузер"&gt;
      &lt;action name="Execute"&gt;&lt;command&gt;firefox&lt;/command&gt;&lt;/action&gt;
    &lt;/item&gt;
    &lt;separator/&gt;
    &lt;item label="Перезапустить"&gt;
      &lt;action name="Restart"&gt;&lt;/action&gt;
    &lt;/item&gt;
    &lt;item label="Выйти"&gt;
      &lt;action name="Exit"&gt;&lt;/action&gt;
    &lt;/item&gt;
  &lt;/menu&gt;
&lt;/openbox_menu&gt;</code></pre>

<p>Меню вызывается правой кнопкой по рабочему столу. Пункты можно группировать в подменю и добавлять свои команды. После изменения <code>menu.xml</code> выполните <code>openbox --reconfigure</code>.</p>

<p>Если не хочется вручную перечислять программы, установите <code>obmenu-generator</code> или <code>menu-cache</code>. Они собирают меню из файлов приложений и экономят время на больших системах.</p>

<h2>Автозапуск</h2>

<pre><code># ~/.config/openbox/autostart
tint2 &amp;
nm-applet &amp;
feh --bg-fill ~/wallpapers/01.jpg &amp;
picom &amp;</code></pre>

<p>Каждая строка завершается символом <code>&amp;</code>, иначе Openbox будет ждать завершения программы. Для программ, которые должны перезапускаться, используйте отдельный сценарий или пользовательскую службу <code>systemd</code>.</p>

<h2>Панель <code>tint2</code></h2>

<pre><code># Создать конфиг из примера
mkdir -p ~/.config/tint2
cp /etc/xdg/tint2/tint2rc ~/.config/tint2/tint2rc

# Запустить панель
tint2 -c ~/.config/tint2/tint2rc

# Открыть редактор настроек, если он установлен
tint2conf</code></pre>

<p><code>tint2</code> показывает список задач, трей, часы и громкость. Панель легко настроить под узкий экран: уменьшите высоту и отключите ненужные элементы. Если цвет панели не виден на светлом фоне, проверьте параметры <code>background_color</code> и <code>taskbar_mode</code>.</p>

<h2>Оформление окон</h2>

<pre><code># Доступные темы Openbox
ls /usr/share/themes/ | head -20

# Выбрать тему через obconf
obconf

# Или указать в rc.xml
# &lt;theme&gt;&lt;name&gt;Adwaita-dark&lt;/name&gt;&lt;/theme&gt;</code></pre>

<p>Тема Openbox задаёт рамки и кнопки окон, а тема GTK и иконок настраивается отдельно. Для единого вида подберите похожие варианты, как описано в статье про тёмную тему.</p>

<h2>Правила для приложений</h2>

<pre><code>&lt;applications&gt;
  &lt;application class="Gimp"&gt;
    &lt;decor&gt;no&lt;/decor&gt;
    &lt;maximized&gt;yes&lt;/maximized&gt;
  &lt;/application&gt;
  &lt;application class="pavucontrol" type="normal"&gt;
    &lt;state&gt;floating&lt;/state&gt;
  &lt;/application&gt;
&lt;/applications&gt;</code></pre>

<p>Правила позволяют убрать рамки у полноэкранных программ или сделать служебное окно плавающим. Узнать класс окна можно через <code>xprop</code>. Добавляйте правила по одному и проверяйте результат сразу.</p>

<h2>Проверка и откат</h2>

<pre><code># Проверить XML и перезагрузить настройки
openbox --check
openbox --reconfigure

# Сохранить копии перед правками
cp ~/.config/openbox/rc.xml ~/.config/openbox/rc.xml.bak
cp ~/.config/openbox/menu.xml ~/.config/openbox/menu.xml.bak

# Вернуть копию при ошибке
cp ~/.config/openbox/rc.xml.bak ~/.config/openbox/rc.xml</code></pre>

<p>Резервная копия особенно полезна при правке <code>XML</code>: одна лишняя скобка может помешать запуску оболочки. Если после перезагрузки клавиши не работают, верните файл и проверьте его по шагам.</p>

<h2>Частые ошибки</h2>

<ul>
 <li>Меню не появляется, проверьте <code>menu.xml</code> и команду перезагрузки</li>
 <li>Клавиши не работают, проверьте синтаксис <code>rc.xml</code> и конфликт с приложением</li>
 <li>Панель не запускается, добавьте <code>tint2</code> в <code>autostart</code> с символом <code>&amp;</code></li>
 <li>Фон сбрасывается после входа, проверьте команду <code>feh</code> в автозапуске</li>
 <li>Окно открывается с рамкой, проверьте класс приложения в правилах</li>
</ul>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="http://openbox.org/wiki/Help:Contents">Документация Openbox</a>, клавиши и правила</li>
 <li><a href="https://wiki.archlinux.org/title/Openbox">ArchWiki: Openbox</a>, установка и настройка</li>
</ul>

<h2>Заключение</h2>

<p>Openbox даёт стабильный рабочий стол с минимальным расходом ресурсов. Начните с копии файлов из <code>/etc/xdg/openbox</code>, назначьте несколько клавиш, добавьте меню и панель <code>tint2</code>. Проверяйте конфиг перед перезагрузкой и храните резервные копии рядом.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/i3status-polybar-lemonbar">Статья о строке состояния в i3</a></small></p>
