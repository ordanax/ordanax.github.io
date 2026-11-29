---
layout: post
title: "Частичное обновление: почему нельзя и как поймать при «-Syu»"
description: "Почему partial update (частичное обновление) pacman -Syu опасен для Arch Linux, какие риски несет и как безопасно откатить или избежать проблемы"
date: 2026-11-29 00:00:00 +0300
permalink: /partial-upgrade
categories:
  - linux
  - arch linux
  - system
tags:
  - arch-linux
  - pacman
  - upgrade
  - partial
  - system
---
<p>Многие пользователи Arch Linux сталкивались с предупреждением pacman: «warning: local is newer than core» или «warning: exists on filesystem». Частичное обновление (`sudo pacman -Syu` с некоторыми флагами) — одна из самых частых причин поломки системы. В этом гайде мы разберем, что такое partial update, почему этоdangerous и как поступать правильно.</p>

<h2>Что такое частичное обновление</h2>

<p>Частичное обновление — это когда вы обновляете только некоторые пакеты, а не всю систему командой <code>sudo pacman -Syu</code>. Обычно это происходит намеренно или по ошибке:</p>

<pre><code># Ошибочное частичное обновление
sudo pacman -S nvidia      # обновить только nvidia
sudo pacman -Syu --ignore linux  # обновить всё, кроме linux

# Или интерактивный выбор
sudo pacman -Suy           # обновить всё, чтоask</code></pre>

<h2>Почему partial update ОПАСЕН</h2>

<p>Arch Linux построен на модели «rolling release», когда все пакеты в системе должны быть в синхронизации. Частичное обновление ломает эту баланс:</p>

<ul>
 <li><strong>Конфликт версий</strong> — один пакет обновлен, а зависимости остались старыми</li>
 <li><strong>Коррупция базы данных pacman</strong> — база <code>/var/lib/pacman/sync/</code> становится нестабильной</li>
 <li><strong>Критические библиотеки</strong> — например, glibc, systemd, libavre обновлены частями, система не запускается</li>
 <li><strong>«Exists on filesystem» error</strong> — конфликт файлов между пакетами</li>
</ul>

<h2>Частые ошибки и предупреждения</h2>

<h3>1. <code>warning: local is newer than core</code></h3>

<pre><code>Это значит, что у вас в системе версия пакета НОВЕЕ, чем в официальных репозиториях.
Чаще всего happens когда:
- Вы устанавливали пакет из AUR вручную
- Обновляли часть системы, но не все
- Кэш pacman был очищен после частичного обновления</code></pre>

<h3>2. <code>error: exists on filesystem</code></h3>

<pre><code>Два пакета пытаются установить один и тот же файл. Пример:
- linux и linux-lts имеют общие файлы
- multilib пакеты (lib32-*)
- Пользовательские PKGBUILD перезаписывают официальные файлы</code></pre>

<h3>3. <code>error: failed to commit transaction (invalid or corrupted package)</h3>

<pre><code>База данных pacman повреждена. Часто happens после:
- Прерванного обновления (-Syu, прервано посередине)
- Выключения ноутбука в процессе передачи данных</code></pre>

<h2>Как безопасно поступать</h2>

<h3>Вариант 1: Полное обновление (рекомендуется)</h3>

<pre><code>Всегда используйте полное обновление:
sudo pacman -Syu

# Если чего-то не хватает, установите нужный пакет отдельно:
sudo pacman -S <package-name></code></pre>

<h3>Вариант 2: Использование --ignore с осторожностью</h3>

<pre><code>Если нужно пропустить конкретный проблемный пакет:
sudo pacman -Syu --ignore=nvidia,nvidia-utils,linux

# НЕ рекомендуется игнорировать core, extra, testing пакеты
# Это гарантированно приведет к развалению системы</code></pre>

<h3>Вариант 3: Сначала обновить mirrorlist</h3>

<pre><code>Если проблемы с зеркалами:
sudo reflector --latest 5 --protocol https --save /etc/pacman.d/mirrorlist
sudo pacman -Syu</code></pre>

<h2>Как восстановить после частичного обновления</h2>

<h3>Восстановление из кэша pacman</h3>

<pre><code># Показать что есть в кэше
ls /var/cache/pacman/pkg/

# Восстановить конкретный пакет из кэша
pacman -U /var/cache/pacman/pkg/problem-package-версия-1-x86_64.pkg.tar.zst

# Полная пересборка системы (если совсем ладно)
sudo pacman -Scc  # очистить кэш полностью
sudo pacman -Suy  # полное обновление</code></pre>

<h3>Восстановление из снапшота</h3>

<pre><code># Если делали снапшоты заранее (Timeshift, Btrfs)
# Выбрать прошлый снапшот в меню загрузчика или Timeshift

# Ручная восстановление Btrfs
sudo btrfs subvolume snapshot @_before-broken /@_recovery
# Или mount previous subvolume and copy /etc, /var</code></pre>

<h2>Когда partial update ОПОЗНАВЛИВАЕТСЯ нормально</h2>

Есть случаи, когда обновление отдельного пакета допустимо:</p>

<ul>
 <li>Обновление приложения из AUR (но лучше использовать helpers вроде yay/paru)</li>
 <li>Установка нового пакета, который не является зависимостью critical-системы</li>
 <li>Обновление документации или optional-пакетов</li>
</ul>

<h2>Полезные команды диагностики</h2>

<pre><code># Проверить целостность всех файлов pacman
sudo pacman -Qkk

# Показать все конфликтующие файлы
sudo pacman -Qk | grep "invalid or corrupted"

# Проверить, какие пакеты явно установлены (не зависимости)
pacman -Qqe

# Список orphan (зависимостей без пакетов)
pacman -Qdt</code></pre>

<h2>Заключение</h2>

<p>Частичное обновление в Arch Linux — этоalways риск, который usually ends in system breakage. Правила:</p>

<ol>
 <li>Всегда используйте <code>sudo pacman -Syu</code> для полного обновления</li>
 <li>Никогда не игнорируйте репозитории <code>core</code>, <code>extra</code>, <code>testing</code> при обновлении</li>
 <li>Если нужно обновить отдельный пакет — делайте полное обновление, а потом отдельно обновляйте нужный</li>
 <li>Сохраняйте кэш pacman (настройте <code>CacheSize</code>)</li>
 <li>Делайте снапшоты перед крупными обновлениями</li>
</ol>

<p><small>Эта статья является частью серии по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/2026-11-29-first-boot-after-fail.md">Статья про первую загрузку после сбоя</a></small></p>
