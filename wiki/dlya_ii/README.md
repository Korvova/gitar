# Рука гитары: всё о проекте для ИИ, который видит его впервые

Прочитай эту страницу целиком: в ней суть и нынешнее состояние. Дальше открывай страницы по ссылкам в том порядке, в каком они стоят. Если по ссылкам ходить не умеешь, вся вики лежит одним файлом: [vsya_viki.md](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/dlya_ii/vsya_viki.md).

## Что за проект

Тренажёр, который учит играть на гитаре **руками**, а не глазами. Пальцы левой руки лежат на четырёх маленьких тележках на грифе. Моторы возят тележки поперёк грифа, от струны к струне, а вся платформа едет вдоль грифа, от лада к ладу. Пальцы сами оказываются на аккорде, ученик нажимает и чувствует щелчок, как будто прижал струну.

Чем отличается от того, что продаётся: обычные тренажёры и умные гитары показывают, куда ставить пальцы, или слушают игру. Этот сам ставит пальцы.

Есть два режима:

- **учитель** — моторы ведут пальцы;
- **ученик** — моторы отпущены, ученик двигает тележки сам, а датчики видят, где пальцы.

Всё печатается на 3D-принтере и собирается на винтах. Сейчас это прототип, цель — серийное изделие.

## Где мы сейчас — 16.12.2026

- **Привод тележки выбран:** мотор GB1806 крутит венец с 8 зубьями, венец тянет ленту PETG 0,4 × 5 мм с отверстиями, лента возит тележку. На ручном стенде работает.
- **Щелчок придуман и проверен:** тележка едет по доске во всю ширину грифа, доска — клавиша. Палец нажал, доска качнулась и толкнула кнопку. Проводов к тележке нет. Пробный узел щёлкает хорошо.
- **Блок на две тележки** начерчен, файлы для печати готовы. Следующий шаг — напечатать, собрать и испытать. До испытания его не меняем.
- **Полный гриф** — это два таких блока лицом друг к другу, четыре тележки через 14 мм. Чертить его будем после испытания.
- **Езда вдоль грифа:** под тонкой плитой грифа идёт толкатель с зубчатой рейкой, мотор стоит в корпусе гитары. Пока только в модели.
- **Корпус гитары** («дека») начерчен в стиле гранёной машины, в рост не напечатан.
- **Правая рука:** узел из шести печатных струн с датчиками собран и работает ещё с сентября, звук делает страница в браузере. Сейчас не развиваем.
- **Электроника:** есть своя плата на ESP32 с четырьмя шаговыми моторами. Для нынешних моторов GB1806 нужны другие драйверы (FOC).
- **Подсказки вибрацией** (браслет на руку) — задумка, не начато.

Механика подробно, с разрезами, условиями и 3D-файлами — в отдельной папке: [задание для ИИ по узлу с тележками](https://github.com/Korvova/gitar/tree/main/3-0/dizajn/zadanie_dlya_ii).

## Как искали привод тележки

| Когда, 2026 | Что пробовали | Чем кончилось |
|---|---|---|
| июль | шнур на барабанах, моторы в корпусе | люфт, трудно натянуть |
| сентябрь | «палка»: кривошип в корпусе, лента вдоль грифа, рычаг у тележки | собрали, все четыре тележки ездят. Но рычаг в 5 раз умножает люфт, есть мёртвые точки, палец плохо чувствует ход |
| начало октября | магниты и бегущие катушки | едет слабо |
| октябрь – ноябрь | мотор прямо в тележке и механизмы вокруг него: рейка, телескоп, рольганг, рейки на эксцентриках | телескоп работал, но всё упёрлось в толщину грифа, сборку или габарит |
| конец ноября | зубчатые ремни TPU поперёк грифа | TPU растягивается и не возвращается |
| начало декабря | трос на барабане мотора | ездит легко, но нить сложно заводить и натягивать |
| **с 7 декабря** | **лента с отверстиями на зубчатом венце** | **выбрали** |

## Что для проекта важно

- Выглядит и собирается как настоящее изделие, а не самоделка. Никакого клея и скотча, только винты и защёлки.
- Печать без поддержек. Если детали нужна поддержка, переделываем деталь или делим её на две.
- Собирается руками, к каждому винту прямо подходит отвёртка.
- Гриф под рукой шириной 52 мм, бока гладкие, ничего не торчит.
- Палец лежит низко: верх тележки не выше 26 мм от низа грифа.
- Нажимать туго, как настоящую струну. Облегчать не нужно.
- Под пальцем ничего неподвижного: кожу не должно прищемить.
- Несущие места около 2 мм, без тонких хлипких выступов.

## Что читать

**Сначала — то, что верно сейчас:**

| Страница | О чём | Размер |
|---|---|---|
| [Хроника](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/hronika.md) | всё по датам: что случилось и чем кончилось, новые сверху. Если страницы спорят между собой, верить хронике | 155 КБ |
| [Корпус и дека](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-korpus.md) | требования с номерами: корпус, гриф, платформа, узел с тележками. Нынешний узел — пункты 3.32–3.53 | 90 КБ |
| [Задание по узлу с тележками](https://raw.githubusercontent.com/Korvova/gitar/main/3-0/dizajn/zadanie_dlya_ii/README.md) | коротко и с картинками: условия, наше решение, слабые места | 25 КБ |
| [Журнал 3D-модели](https://raw.githubusercontent.com/Korvova/gitar/main/3-0/dizajn/nakladki/README.md) | как и почему менялась модель. Самое свежее — начало и заходы 20–26 | 240 КБ |

**Потом — то, что пригодится, но местами устарело:**

| Страница | О чём | Размер |
|---|---|---|
| [Ремни, трос, лента](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-tros-reabilitacija.md) | как пришли к нынешней ленте, моторы GB1806, режим ученика | 90 КБ |
| [Подсказки вибрацией](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-taktilka.md) | главная задумка на будущее | 3 КБ |
| [Тележки](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-telezhki.md) | удобство для пальцев, первые пробы с рукой | 19 КБ |
| [Софт](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-soft.md) | прошивки, пульты в браузере, мелодии | 11 КБ |
| [Электроника и звук](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-elektronika.md) | датчики, звук щипка, MIDI | 7 КБ |
| [Струны, правая рука](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-struny.md) | узел щипка, собран и работает | 7 КБ |
| [План](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-plan.md) | путь до продажи; шаги про привод писались под старую «палку» | 18 КБ |
| [Маркетинг](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-marketing.md) | заметки, зачем это покупателю | 1 КБ |
| [Плата на четыре мотора](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-plata-4-motora.md), [плата на один](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-plata.md) | свои платы под шаговые моторы | 33 и 7 КБ |
| [Как устроен код](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/arxitektura.md), [печать и крепёж](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/pechat-sborka.md), [прошивка ESP32](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/proshivka-esp32.md) | хозяйство проекта | 3, 3 и 7 КБ |

**В конце — история. Нужна, чтобы не предлагать уже пройденное:**

| Тема | Страницы |
|---|---|
| Привод «палка», отложен | [гриф](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-grif.md), [гриф под тележки](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-grif-pod-telezhki.md), [гриф в деке](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-grif-v-deke.md), [дека с четырьмя моторами](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-grif-v-deke-ot-astra.md), [рычаг, шатун, сектор](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-variant-s-telezhkami.md), [датчик положения](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-polozhenie-telezhek.md) |
| Как собирали «палку» | [короткий гриф](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-sborka-korotkij-grif.md), [гриф с декой](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-sborka-grif.md), [секция-1](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-instrukcija-sborki.md), [гриф с моторами](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-instrukcija-grif.md) |
| Магниты, отложены | [первая версия](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-magnitnaja-versija.md), [вторая](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-magnitnaja-versija-2.md), [магнит и кривошип](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-magnitnyj-krivoshyp.md), [инструкция](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-instrukcija-magnit.md) |
| Мотор в тележке, телескоп, шагоход | [страница на 180 КБ](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-motorchik-v-telezhki.md) |
| Трос | [как завести нить](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-instrukcija-nit.md) |
| Корпус из фанеры | [лазерная резка](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-sborka-lazernaja-rezka.md) |
| Сдвиг руки вдоль грифа | [идея «затвор» под большим пальцем](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-peremeshchenie-po-grifu.md) |
| Прочее | [старое оглавление](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/index.md) — раздел «Сейчас в работе» в нём устарел; [старые вложения](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/t-3d-modeli.md) — почти пустая |

## Как читать вики

- Значки: ✅ сделано, ⌛ в работе, ⬜ не начато, ⚠️ частично, 💤 отложено, ❌ отклонено.
- Номер вроде 3.46 — это требование. Первая цифра — страница, вторая — пункт.
- Ссылки внутри страниц вида `/homepage/…/t-korpus` ведут на старую вики и не откроются. Та же страница лежит здесь: `wiki/t-korpus.md`.
- Картинки с адресом `/homepage/…/.files/…` остались в старой вики, их не видно.
- «Владелец» — автор идеи и хозяин проекта. Его слова в кавычках важнее любых расчётов.
- Где написано «по расчёту» или «в модели», на железе это ещё не проверяли.
