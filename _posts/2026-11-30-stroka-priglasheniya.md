---
layout: post
title: "Строка приглашения: starship и pure"
description: "Как заменить стандартное приглашение на starship или pure, настроить видимые модули, убрать лишние проверки и перенести конфиг между оболочками"
date: 2026-11-30 11:20:00 +0300
scheduled: true
permalink: /stroka-priglasheniya
categories:
  - linux
  - arch linux
  - shell
tags:
  - arch-linux
  - shell
  - prompt
  - config
---
<p>Строка приглашения показывает каталог, ветку репозитория и результат последней команды. Стандартный вариант часто слишком скудный, а самодельный со временем разрастается и начинает тормозить запуск оболочки. Два готовых варианта, <code>starship</code> и <code>pure</code>, дают аккуратный вид без большого конфига.</p>

<h2>Установка <code>starship</code></h2>

<pre><code>paru -S starship

# Для Bash добавить в ~/.bashrc
eval "$(starship init bash)"

# Для Zsh добавить в ~/.zshrc
eval "$(starship init zsh)"

# Для fish добавить в ~/.config/fish/config.fish
starship init fish | source</code></pre>

<p>Строка инициализации подключает утилиту к конкретной оболочке. После изменения конфига откройте новый терминал или выполните <code>source ~/.bashrc</code>. Проверить результат можно командой <code>starship --version</code>.</p>

<h2>Настройка модулей</h2>

<pre><code># ~/.config/starship.toml
format = "$directory$git_branch$git_status$cmd_duration\n$character"

[directory]
truncation_length = 3

[python]
disabled = true

[cmd_duration]
min_time = 2000</code></pre>

<p>Поле <code>format</code> задаёт порядок частей строки. Модуль <code>directory</code> показывает путь и ограничивает его длину, <code>git_branch</code> и <code>git_status</code> добавляют сведения о репозитории. Модуль <code>cmd_duration</code> появляется только после команды длиннее двух секунд. Не нужные блоки отключают через <code>disabled = true</code>.</p>

<h2>Скорость отображения</h2>

<pre><code># Проверить время запуска оболочки
time bash -i -c exit

# Убрать тяжёлые проверки в больших репозиториях
[git_status]
disabled = true</code></pre>

<p>Каждый модуль запрашивает сведения у системы или у программы контроля версий. На большом репозитории это может занимать заметное время. Если новый терминал открывается медленно, отключите модули один за другим и найдите тот, который даёт задержку. Обычно достаточно убрать проверку статуса и показа языка проекта.</p>

<h2>Вариант <code>pure</code> для <code>Zsh</code></h2>

<pre><code>paru -S zsh-pure-prompt

# В ~/.zshrc
fpath=(/usr/share/zsh/site-functions $fpath)
autoload -Uz promptinit
promptinit
prompt pure</code></pre>

<p><code>pure</code> работает только в <code>Zsh</code> и даёт минималистичный вид без настройки модулей. Он показывает каталог, ветку и время выполнения команды. Этот вариант подойдёт тем, кто не хочет разбираться с отдельным файлом настроек и предпочитает одинаковый вид приглашения.</p>

<h2>Перенос настроек</h2>

<pre><code># Скопировать конфиг на другую машину
scp ~/.config/starship.toml user@host:~/.config/starship.toml

# Хранить файл вместе с остальными dot-файлами
ls -la ~/.config/starship.toml</code></pre>

<p>Конфиг одного файла легко положить в репозиторий с настройками и восстановить после переустановки системы. Не включайте в него токены и пути с личной информацией. Проверьте, что на новой машине установлена та же версия утилиты: имена ключей иногда меняются.</p>

<h2>Итог</h2>

<p>Для большинства задач хватит <code>starship</code> с коротким списком модулей. Если вы работаете только в <code>Zsh</code> и хотите минимум настроек, возьмите <code>pure</code>. В обоих случаях следите за временем запуска оболочки и отключайте проверки, которые не дают пользы каждый день.</p>
