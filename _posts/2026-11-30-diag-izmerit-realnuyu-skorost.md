---
layout: post
title: "Diag: измерить реальную скорость интернета в консоли"
description: "Как замерить скорость интернета через speedtest-cli и fast: выбор сервера, проверка результата и интерпретация показателей"
date: 2026-11-30 13:55:00 +0300
scheduled: true
permalink: /diag-izmerit-realnuyu-skorost
categories:
  - linux
  - arch linux
  - network
tags:
  - arch-linux
  - network
  - speed
  - diagnostics
---
<p>Скорость интернета важна для выбора тарифа и оценки качества связи. В консоли есть несколько инструментов: <code>speedtest-cli</code> и <code>fast</code> от Netflix. Они показывают пиковую скорость загрузки и выгрузки, но не всегда корректно отражают реальную пропускную способность.</p>

<h2>speedtest-cli</h2>

<pre><code>sudo pacman -S speedtest-cli
speedtest-cli
speedtest-cli --server 12345
speedtest-cli --simple
speedtest-cli --list | grep 'Moscow'</code></pre>

<p><code>speedtest-cli</code> использует сервер Ookla и показывает время ответа, загрузку и выгрузку. Параметр <code>--server</code> задаёт конкретный сервер, а <code>--simple</code> выводит только цифры. Список серверов можно получить командой <code>--list</code>.</p>

<h2>fast от Netflix</h2>

<pre><code>sudo pacman -S fast
fast
fast --server-id 12345
fast --list</code></pre>

<p><code>fast</code> использует серверы Netflix и даёт более стабильные результаты. Он также показывает задержку и качество соединения. Для точных измерений лучше использовать несколько серверов и усреднить результаты.</p>

<h2>Интерпретация</h2>

<pre><code>speedtest-cli
# Пример вывода:
# Ping: 5.123 ms
# Download: 123.45 Mb/s
# Upload: 45.67 Mb/s</code></pre>

<ul>
  <li><code>Ping</code>: время ответа, чем меньше, тем лучше;</li>
  <li><code>Download</code>: скорость загрузки;</li>
  <li><code>Upload</code>: скорость выгрузки;</li>
  <li>Значение в <code>Mb/s</code> отличается от <code>MB/s</code>: 8 × <code>MB/s</code> = <code>Mb/s</code>.</li>
</ul>

<h2>Частые ошибки</h2>

<ul>
  <li>измерение с другого устройства, а не с того, на котором запущена команда;</li>
  <li>использование VPN или прокси, которые замедляют соединение;</li>
  <li>одновременная загрузка других файлов;</li>
  <li>выбор сервера в другой стране, который даёт заниженные показатели;</li>
  <li>неверная интерпретация единиц измерения.</li>
</ul>

<h2>Итог</h2>

<p>Используйте <code>speedtest-cli</code> или <code>fast</code> для измерения скорости. Выбирайте ближайший сервер и проводите несколько тестов, чтобы получить усреднённый результат. Не забывайте про VPN и другие приложения, которые могут влиять на скорость.</p>
