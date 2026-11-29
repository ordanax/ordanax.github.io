---
layout: post
title: "Bluetooth-наушники не подключаются или тихо играют"
description: "Что делать, если наушники отваливаются после обновления: A2DP, Endpoint unregistered, кодек, профиль и переподключение устройства"
date: 2026-11-29 20:57:54 +0300
permalink: /bluetooth-naushniki-ne-podklyuchayutsya
categories:
  - linux
  - arch linux
  - audio
tags:
  - arch-linux
  - bluetooth
  - pipewire
  - audio
  - a2dp
---
<p>Наушники подключались месяцами, а после обновления перестали издавать звук или начали отключаться через минуту. В журнале при этом встречается сообщение <code>Endpoint unregistered</code>. Ниже разобрано, что оно означает и какие шаги реально помогают.</p>

<h2>Проверьте службу и состояние адаптера</h2>

<pre><code># Состояние Bluetooth
systemctl status bluetooth
rfkill list

# Информация об устройстве
bluetoothctl info МАС-АДРЕС

# Журнал службы
journalctl -u bluetooth -n 100 --no-pager</code></pre>

<p>Если адаптер заблокирован через rfkill, сначала разблокируйте его. Если служба упала, перезапустите <code>sudo systemctl restart bluetooth</code> и повторите подключение.</p>

<h2>Что такое Endpoint unregistered</h2>

<p>Это сообщение означает, что звуковой endpoint был снят с регистрации во время выбора кодека. Проще говоря, переговоры о формате звука сорвались. Часто помогает повторное подключение после перезапуска служб:</p>

<pre><code>sudo systemctl restart bluetooth
systemctl --user restart pipewire pipewire-pulse wireplumber

# Удалить устройство и подключить заново
bluetoothctl remove МАС-АДРЕС
bluetoothctl power on
bluetoothctl scan on
bluetoothctl pair МАС-АДРЕС
bluetoothctl connect МАС-АДРЕС</code></pre>

<p>После переподключения проверьте, что выбран профиль с высоким качеством звука, а не режим звонка.</p>

<h2>Профиль A2DP</h2>

<pre><code># Карты Bluetooth-устройств
pactl list cards

# Выбрать профиль высокого качества
pactl set-card-profile индекс a2dp-sink

# Проверить источник
pactl list short sinks</code></pre>

<p>В <code>pavucontrol</code> на вкладке «Конфигурация» выберите профиль с высоким качеством воспроизведения. Если включён режим гарнитуры, качество становится низким, а звук кажется тихим.</p>

<h2>Тихий звук</h2>

<p>Проверьте три уровня громкости: на самих наушниках, в системном микшере и в приложении. Для Bluetooth часто работает абсолютная громкость, когда система и устройство синхронизируют значение. Поднимите уровень через <code>pactl set-sink-volume</code>, затем проверьте физические кнопки на наушниках.</p>

<pre><code># Поднять громкость выхода
pactl set-sink-volume @DEFAULT_SINK@ 80%

# Снять блокировку
pactl set-sink-mute @DEFAULT_SINK@ 0</code></pre>

<h2>Отключение после обновления</h2>

<ul>
 <li>Проверьте, установлен ли пакет linux-firmware, в нём есть прошивки адаптера</li>
 <li>Посмотрите журнал ядра на ошибки о прошивке или сбое радиомодуля</li>
 <li>Отключите и включите адаптер через bluetoothctl</li>
 <li>Удалите сопряжение и создайте его заново, если версия BlueZ изменилась</li>
</ul>

<h2>Советы для стабильности</h2>

<p>Держите наушники рядом с компьютером во время сопряжения. Отключите ненужные устройства, которые одновременно подключены к тому же адаптеру. Если используется кодек LDAC и звук прерывается, перейдите на AAC или aptX.</p>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://wiki.archlinux.org/title/Bluetooth">ArchWiki: Bluetooth</a>, сопряжение и устранение неисправностей</li>
 <li><a href="https://wiki.archlinux.org/title/PipeWire">ArchWiki: PipeWire</a>, профили Bluetooth-устройств</li>
</ul>

<h2>Заключение</h2>

<p>Большинство проблем с Bluetooth-наушниками после обновления решаются перезапуском служб и повторным сопряжением. Если звук тихий, проверьте профиль A2DP и уровень на трёх сторонах сразу. Сообщение <code>Endpoint unregistered</code> указывает на срыв выбора кодека, а не на поломку наушников.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/dva-mikrofona-obedinenie">Статья об объединении микрофонов</a></small></p>
