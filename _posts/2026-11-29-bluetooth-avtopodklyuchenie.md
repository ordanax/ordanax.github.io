---
layout: post
title: "Автоподключение Bluetooth-наушников после перезагрузки"
description: "Почему наушники не подключаются сами после включения компьютера: trust в bluetoothctl, AutoEnable, автоподключение в BlueZ и повторное сопряжение"
date: 2026-11-29 00:00:00 +0300
permalink: /bluetooth-avtopodklyuchenie
categories:
  - linux
  - arch linux
  - bluetooth
tags:
  - arch-linux
  - bluetooth
  - bluez
  - pipewire
  - audio
---
<p>Наушники сопряжены и работают, но после каждой перезагрузки приходится заходить в меню и нажимать «Подключить». На самом деле BlueZ умеет восстанавливать соединение сам, если устройство помечено как доверенное и адаптер включается при старте. Ниже проверка по шагам, которая убирает ручное нажатие.</p>

<h2>Шаг 1: проверьте, доверено ли устройство</h2>

<pre><code># Список сопряжённых устройств с адресами
bluetoothctl devices

# Информация об устройстве
bluetoothctl info МАС-АДРЕС</code></pre>

<p>В выводе должна быть строка <code>Trusted: yes</code>. Если там стоит <code>no</code>, система не станет подключаться без участия пользователя. Исправляется одной командой:</p>

<pre><code>bluetoothctl trust МАС-АДРЕС
bluetoothctl info МАС-АДРЕС | grep -i trusted</code></pre>

<p>Флаг доверия сохраняется между перезагрузками, поэтому достаточно выполнить его один раз.</p>

<h2>Шаг 2: проверьте питание адаптера</h2>

<pre><code>rfkill list bluetooth
bluetoothctl show | grep -i -E 'Powered|State'</code></pre>

<p>Если адаптер остаётся выключенным, включите автовключение в файле <code>/etc/bluetooth/main.conf</code>:</p>

<pre><code>[General]
AutoEnable=true</code></pre>

<p>После правки перезапустите службу через <code>sudo systemctl restart bluetooth</code>. Без включённого адаптера никакое автоподключение не сработает.</p>

<h2>Шаг 3: посмотрите журнал при загрузке</h2>

<pre><code># Сообщения службы Bluetooth за текущую загрузку
journalctl -b -u bluetooth --no-pager | tail -60

# Успешные и неудачные попытки подключения
journalctl -b | grep -i -E 'bluetooth|connect|pair' | tail -40</code></pre>

<p>Если в журнале видно попытку подключения и сразу отключение, причина часто в самом устройстве: наушники не вышли из режима ожидания или уже подключены к телефону. Отключите их от других устройств и повторите тест.</p>

<h2>Шаг 4: удалите и создайте сопряжение заново</h2>

<p>Старые записи иногда мешают новым, особенно после смены версии BlueZ или адаптера:</p>

<pre><code>bluetoothctl power on
bluetoothctl remove МАС-АДРЕС
bluetoothctl scan on
bluetoothctl pair МАС-АДРЕС
bluetoothctl trust МАС-АДРЕС
bluetoothctl connect МАС-АДРЕС</code></pre>

<p>Затем перезагрузитесь и проверьте, подключились ли наушники без вашего участия. Проверить результат можно через <code>bluetoothctl devices Connected</code>.</p>

<h2>Шаг 5: если устройство подключается, но звука нет</h2>

<p>Иногда соединение восстанавливается, но остаётся голосовой профиль с низким качеством. Выберите профиль воспроизведения:</p>

<pre><code># Карты Bluetooth-устройств
pactl list cards | grep -i -E 'Name:|Active Profile:'

# Выбрать профиль высокого качества
pactl set-card-profile индекс_карты a2dp-sink

# Сделать выход основным
pactl set-default-sink индекс_выхода</code></pre>

<p>Подробнее о разнице между профилями написано в статье про Bluetooth-кодеки и в статье о качестве звука вместе с микрофоном.</p>

<h2>Когда нужен собственный сценарий</h2>

<p>Некоторые наушники не инициируют подключение после включения компьютера. Тогда помогает небольшая служба, которая через несколько секунд после входа выполняет команду подключения:</p>

<pre><code># ~/.config/systemd/user/headphones-connect.service
[Unit]
Description=Connect Bluetooth headphones

[Service]
Type=oneshot
ExecStart=/usr/bin/bluetoothctl connect МАС-АДРЕС

[Install]
WantedBy=default.target</code></pre>

<pre><code>systemctl --user daemon-reload
systemctl --user enable --now headphones-connect.service</code></pre>

<p>Задержку можно добавить через <code>ExecStartPre=/bin/sleep 5</code>, если адаптер ещё не готов к моменту запуска службы. Такой способ подходит как временное решение, когда прошивка наушников не умеет сама предлагать соединение.</p>

<h2>Частые ошибки</h2>

<ul>
 <li>Устройство не помечено доверенным, проверьте флаг trust</li>
 <li>Адаптер выключен после загрузки, включите AutoEnable</li>
 <li>Наушники подключены к телефону и не отвечают компьютеру</li>
 <li>Сопряжение создано старой версией BlueZ, удалите его и создайте заново</li>
 <li>Соединение есть, но выбран голосовой профиль, выберите a2dp-sink</li>
</ul>

<h2>Проверка результата</h2>

<pre><code>bluetoothctl devices Connected
pactl list short sinks
pactl info | grep -i 'Default Sink'</code></pre>

<p>Если после перезагрузки устройство появилось в списке подключённых и выбрано выходом по умолчанию, настройка завершена. Дальше можно не открывать меню Bluetooth вручную.</p>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://wiki.archlinux.org/title/Bluetooth">ArchWiki: Bluetooth</a>, сопряжение и автоподключение</li>
 <li><a href="https://wiki.archlinux.org/title/PipeWire">ArchWiki: PipeWire</a>, профили звуковых устройств</li>
</ul>

<h2>Заключение</h2>

<p>Автоподключение Bluetooth-наушников зависит от двух условий: доверия к устройству и включённого адаптера. Проверьте <code>bluetoothctl info</code> и <code>AutoEnable</code>, затем пересоздайте сопряжение, если старые записи мешают. Когда прошивка наушников не восстанавливает соединение сама, поможет небольшая пользовательская служба с командой подключения.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/bluetooth-wifi-konflikt">Статья о конфликте Bluetooth и Wi-Fi</a></small></p>
