---
layout: post
title: "Нет звука, если выключен WirePlumber: проверка служб и D-Bus"
description: "Что делать, когда PipeWire работает, но звука нет: состояние пользовательских служб WirePlumber, журнал, конфликт с pipewire-media-session и сессия D-Bus"
date: 2026-11-29 00:00:00 +0300
permalink: /net-zvuka-wireplumber
categories:
  - linux
  - arch linux
  - audio
tags:
  - arch-linux
  - pipewire
  - wireplumber
  - dbus
  - audio
---
<p>PipeWire установлен, но список выходов пуст, а приложения жалуются на отсутствие устройства. Частая причина, пользовательская служба WirePlumber не запустилась. Она отвечает за маршрутизацию и создаёт выходы, поэтому без неё звуковой сервер есть, а звука нет.</p>

<h2>Проверьте состояние служб</h2>

<pre><code># Состояние пользовательских служб
systemctl --user status wireplumber
systemctl --user status pipewire pipewire-pulse

# Список выходов и источников
pactl list short sinks
pactl list short sources

# Общая информация
pactl info</code></pre>

<p>Если <code>pactl info</code> пишет, что сервер недоступен, проблема с PipeWire. Если сервер есть, а выходов нет, разбирайте WirePlumber.</p>

<h2>Ручной запуск</h2>

<pre><code># Запустить и включить службу
systemctl --user enable --now wireplumber

# Перезапустить весь звуковой стек
systemctl --user restart pipewire pipewire-pulse wireplumber

# Проверить результат
wpctl status</code></pre>

<p>После перезапуска выходы должны появиться в течение секунды. Если служба падает сразу, смотрите журнал:</p>

<pre><code>journalctl --user -u wireplumber -n 50 --no-pager</code></pre>

<h2>Частые причины</h2>

<h3>Конфликт со старым диспетчером</h3>
<p>Одновременно не должны работать WirePlumber и pipewire-media-session. Удалите второй пакет и перезапустите сеанс:</p>

<pre><code>pacman -Q | grep pipewire-media-session
sudo pacman -Rns pipewire-media-session
systemctl --user daemon-reload
systemctl --user restart pipewire wireplumber</code></pre>

<h3>Ошибка в пользовательской конфигурации</h3>
<p>Проверьте каталог <code>~/.config/wireplumber</code>. Временно переименуйте его и перезапустите службу. Если звук вернулся, ошибка в одном из файлов конфигурации, верните их по одному и найдите проблемный.</p>

<h3>Нет активной сессии D-Bus</h3>
<p>Пользовательские службы зависят от шины сеанса. В обычном графическом входе она есть автоматически, а при входе по консоли или через удалённый доступ её может не быть:</p>

<pre><code>echo $DBUS_SESSION_BUS_ADDRESS
loginctl show-user $USER | grep -i linger</code></pre>

<p>Если переменная пуста, запустите команды через <code>dbus-launch</code> или включите сохранение сеанса через <code>loginctl enable-linger $USER</code>. Второй вариант подходит для серверов и ноутбуков, где звуковые службы должны жить без графического входа.</p>

<h3>Служба отключена после обновления</h3>
<p>Иногда обновление пакетов сбрасывает пользовательские единицы. Проверьте статус через <code>systemctl --user is-enabled wireplumber</code> и при необходимости снова включите службу.</p>

<h2>Проверка после исправления</h2>

<pre><code># Выходы должны быть видны
pactl list short sinks

# Проверка воспроизведения
speaker-test -c 2 -t wav

# Текущий статус графа
pw-top</code></pre>

<p>Если тест слышно, маршрутизация восстановлена. Дальше можно возвращать конфигурацию Bluetooth и профили устройств, которые были настроены ранее.</p>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://wiki.archlinux.org/title/WirePlumber">ArchWiki: WirePlumber</a>, настройка диспетчера сеанса</li>
 <li><a href="https://wiki.archlinux.org/title/PipeWire">ArchWiki: PipeWire</a>, устранение неисправностей</li>
</ul>

<h2>Заключение</h2>

<p>При отсутствии звука сначала проверьте не сам сервер, а диспетчер сеанса. Команды <code>systemctl --user status wireplumber</code> и <code>journalctl --user -u wireplumber</code> показывают причину быстрее, чем переустановка пакетов. Большинство случаев решаются включением службы и устранением конфликта со старым диспетчером.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/zvuk-raznye-vyvody">Статья о звуке на разных выходах</a></small></p>
