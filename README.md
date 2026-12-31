# Mi Fitness for Home Assistant

<img src="custom_components/mi_fitness_sergey08/brand/icon.png" alt="Mi Fitness icon" width="96">

[![Validate](https://github.com/sergey08/mi-fitness-integration/actions/workflows/validate.yml/badge.svg)](https://github.com/sergey08/mi-fitness-integration/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Unofficial Home Assistant integration that reads your Xiaomi Mi Fitness cloud data and exposes it as sensors: steps, distance, active calories, active minutes, heart rate, sleep, SpO2, stress, PAI, VO2max, your last workout, and weight and BMI when a scale is on the account.

The watch model does not matter. Data is read at account level: whatever syncs to Mi Fitness on your account shows up, from Xiaomi and Redmi watches and bands to scales. It was built and validated in real use with a Redmi Watch 5 Active on a European account; other devices are not tested one by one.

> **Status: stable.** Version 0.2.1 is the current stable release.

> **Unofficial.** Not affiliated with, authorized or endorsed by Xiaomi. Xiaomi offers no public API for individuals, so this integration talks to a private cloud API that may change or break at any time.

## Requirements

- Home Assistant 2026.11.0 or newer.
- A Xiaomi account with data in Mi Fitness. Open Mi Fitness on your phone and let it sync at least once before connecting.
- A computer, tablet or second screen to open Home Assistant on while you approve the sign-in with your phone. The reason is explained under [Connect your account](#connect-your-account).

## Install

This integration is not in the default Marketplace catalog yet, so add it as a custom repository first:

1. In Home Assistant, open the **Marketplace**.
2. Open the menu (⋮) and choose **Custom repositories**.
3. Add `https://github.com/sergey08/mi-fitness-integration` with category **Integration**.
4. Find **Mi Fitness** in the Marketplace list and download **v0.2.1** (or the latest stable version).
5. Restart Home Assistant.

## Connect your account

Sign-in uses a QR code that you approve with your Xiaomi account on your phone. Your password is never asked for and never stored. Read the steps before you start: the code is only valid for about two minutes.

1. **Open Home Assistant on a computer or another screen**, not on the phone you will approve with. You cannot scan a QR code shown on the same phone. A browser on your computer is fine.
2. Go to **Settings → Devices & services → Add integration** and pick **Mi Fitness**.
3. The first step asks for a country. Leave it empty in most cases; fill it only if your Xiaomi account belongs to a different country than the one selected in Mi Fitness. Press **Submit**.
4. The assistant now shows a QR code. On your phone, open **Settings → Xiaomi Account** and tap the **scanner icon**. Scan the QR code on the computer screen.
5. The phone shows **"Sign in from a new location"**. Tap **Sign in** to approve.
6. Back in Home Assistant, press **Submit**. The assistant waits for the approval and creates the entry.

When it finishes, a **Mi Fitness** device appears under Settings → Devices & services with 21 sensors. Steps, distance, active calories and heart rate should already show today's figures. Sleep, SpO2, stress, workout and weight stay **unknown** if your account has no such data; that is expected, for example if you do not sleep with the watch.

### Things that do not work

- The **Mi Fitness app** cannot scan this code. Its scanner only accepts device pairing codes and answers "QR not supported".
- The **Xiaomi Home device scanner** (add device) cannot scan it either, for the same reason. Use the account scanner in Settings → Xiaomi Account.
- The assistant also shows an approval link as an alternative. It only works in a browser where your Xiaomi account is **already signed in**. Without that session Xiaomi returns an error page or raw JSON instead of the approval screen.

### If the code expires

The QR code is valid for about two minutes. If it expires before you approve, cancel the assistant and start again from step 2 to get a fresh code. Nothing is created until you approve and press Submit, so retrying is harmless.

### Re-authentication

The session is stored in the config entry and renewed automatically when possible, so restarts do not ask you to sign in again. If the session truly expires, Home Assistant shows a re-authentication notice for Mi Fitness. Open it and repeat the same QR approval; your entry, device and sensors stay as they are.

## Sensors

21 sensors, grouped here by what they show. Names follow your Home Assistant language; the integration ships in English, Spanish, German, French, Italian, Dutch and Portuguese.

| Sensor | Unit | Notes |
| --- | --- | --- |
| Steps today | steps | Today's total so far |
| Distance today | km | Today's total so far |
| Active calories today | kcal | Today's total so far |
| Active minutes today | min | May stay unknown until Xiaomi closes the day's figure |
| Heart rate | bpm | Latest reading |
| Resting heart rate | bpm | Today's resting value |
| Average heart rate | bpm | Today's average |
| Maximum heart rate | bpm | Today's maximum |
| Sleep duration | min | Last recorded sleep |
| Deep sleep | min | Stage of the last recorded sleep |
| Light sleep | min | Stage of the last recorded sleep |
| REM sleep | min | Stage of the last recorded sleep |
| Awake time | min | Stage of the last recorded sleep |
| SpO2 | % | Latest blood oxygen reading |
| Average stress | – | Today's average |
| Last workout | timestamp | Sport, duration, distance, calories and heart rate as attributes |
| Weight | kg | Only with a scale on the account |
| BMI | kg/m² | Only with a scale on the account |
| PAI | – | Latest Personal Activity Intelligence score, if your device records it |
| VO2max | ml/kg/min | Latest VO2max estimate, if your device records it |
| Last update | timestamp | When the cloud was last read successfully (diagnostic) |

A sensor with no cloud data shows as **unknown**, never as an invented zero. The exception is today's totals (steps, distance, active calories and minutes): just after midnight, before the first sync of the day, they show 0, because that is the real total so far.

## How fresh is the data?

The integration polls the Xiaomi cloud every 20 minutes. The figures are only as fresh as the last sync from your watch to Mi Fitness on your phone: if the watch has not synced, Home Assistant keeps showing the last values Xiaomi has. There is no Bluetooth connection and no real-time data, and no presence or "wearing it" detection.

## Privacy

- No password: sign-in is approved on your phone, and the password never reaches Home Assistant.
- The stored session works like a password for your Xiaomi account. It lives in the Home Assistant config entry, is redacted from diagnostics, and is only sent to Xiaomi. Treat backups of your Home Assistant configuration accordingly.
- Health data goes from Xiaomi's cloud to your Home Assistant. Nothing is sent anywhere else.

## Limits

- Private, unofficial API: Xiaomi can change it and break this integration without notice.
- Cloud data only, refreshed when Mi Fitness syncs. No Bluetooth, no real time, no presence.
- The session expires eventually; re-authentication is the QR approval again.
- Sleep, SpO2, stress, PAI, VO2max and workouts only appear if your devices record them and Mi Fitness syncs them.

## Troubleshooting

- **"QR not supported" on the phone:** you scanned with Mi Fitness or the Xiaomi Home device scanner. Use Settings → Xiaomi Account → scanner icon instead.
- **Error page or raw JSON after opening the link:** that browser has no Xiaomi session. Sign in to your Xiaomi account in that browser first, or use the QR code.
- **Sensors unknown:** check in Mi Fitness that the data exists and has synced. Sleep sensors stay unknown if you do not sleep with the watch.
- **Steps look stale:** open Mi Fitness and let the watch sync, then wait for the next 20-minute poll. The Last update sensor shows when the cloud was last read.

## Credits

Built on free-licensed work, each piece under its own MIT license:

- [Jenwein/mifit](https://github.com/Jenwein/mifit): QR login and cloud reading, adapted inside the integration with attribution instead of a PyPI dependency that would drag an MCP server into Home Assistant.
- [kevinkwee/Mi-Fitness-Sync](https://github.com/kevinkwee/Mi-Fitness-Sync): portions of the transport, crypto, region mapping and QR login code.
- [batareya16/MiFitnessHass](https://github.com/batareya16/MiFitnessHass): sensor definitions and data mappings. Its password login is not reused.
- [Z-weapon/xiaomi-health](https://github.com/Z-weapon/xiaomi-health): QR config-flow patterns.

See [NOTICE](NOTICE) for full attribution.

## License

MIT. See [LICENSE](LICENSE).

---

# Mi Fitness para Home Assistant

<img src="custom_components/mi_fitness_sergey08/brand/icon.png" alt="Icono de Mi Fitness" width="96">

[![Validate](https://github.com/sergey08/mi-fitness-integration/actions/workflows/validate.yml/badge.svg)](https://github.com/sergey08/mi-fitness-integration/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Integración no oficial de Home Assistant que lee tus datos de la nube de Xiaomi Mi Fitness y los expone como sensores: pasos, distancia, calorías activas, minutos activos, pulso, sueño, SpO2, estrés, PAI, VO2max, último entrenamiento, y peso e IMC cuando hay una báscula en la cuenta.

El modelo de reloj da igual. Los datos se leen a nivel de cuenta: aparece todo lo que sincronice a Mi Fitness en tu cuenta, desde relojes y pulseras Xiaomi y Redmi hasta básculas. Se construyó y validó en uso real con un Redmi Watch 5 Active en una cuenta europea; el resto de dispositivos no está probado uno a uno.

> **Estado: estable.** La versión 0.2.1 es la versión estable actual.

> **No oficial.** Sin afiliación, autorización ni respaldo de Xiaomi. Xiaomi no ofrece API pública para particulares, así que esta integración habla con una API privada de la nube que puede cambiar o romperse en cualquier momento.

## Requisitos

- Home Assistant 2026.11.0 o posterior.
- Una cuenta Xiaomi con datos en Mi Fitness. Abre Mi Fitness en el móvil y deja que sincronice al menos una vez antes de conectar.
- Un ordenador, una tableta u otra pantalla donde abrir Home Assistant mientras apruebas el inicio de sesión con el móvil. El motivo está en [Conectar tu cuenta](#conectar-tu-cuenta).

## Instalación

Esta integración aún no está en el catálogo por defecto del Marketplace, así que primero se añade como repositorio personalizado:

1. En Home Assistant, abre el **Marketplace**.
2. Abre el menú (⋮) y elige **Repositorios personalizados**.
3. Añade `https://github.com/sergey08/mi-fitness-integration` con categoría **Integración**.
4. Busca **Mi Fitness** en la lista del Marketplace y descarga **v0.2.1** (o la última versión estable).
5. Reinicia Home Assistant.

## Conectar tu cuenta

El inicio de sesión usa un código QR que apruebas con tu cuenta Xiaomi en el móvil. La contraseña no se pide en ningún paso y no se guarda. Lee los pasos antes de empezar: el código solo vale unos dos minutos.

1. **Abre Home Assistant en el ordenador u otra pantalla**, no en el móvil con el que vas a aprobar. No puedes escanear un QR mostrado en el mismo móvil. El navegador del ordenador vale.
2. Ve a **Ajustes → Dispositivos y servicios → Añadir integración** y elige **Mi Fitness**.
3. El primer paso pide un país. Déjalo vacío en la mayoría de los casos; rellénalo solo si tu cuenta Xiaomi es de otro país distinto al elegido en Mi Fitness. Pulsa **Enviar**.
4. El asistente muestra ahora un código QR. En el móvil, abre **Ajustes → Cuenta Xiaomi** y toca el **icono del escáner**. Escanea el QR de la pantalla del ordenador.
5. El móvil muestra **«Iniciar sesión desde una nueva ubicación»**. Toca **Iniciar sesión** para aprobar.
6. De vuelta en Home Assistant, pulsa **Enviar**. El asistente espera la aprobación y crea la entrada.

Al terminar aparece un dispositivo **Mi Fitness** en Ajustes → Dispositivos y servicios con 21 sensores. Pasos, distancia, calorías activas y pulso deberían enseñar ya las cifras de hoy. Sueño, SpO2, estrés, entrenamiento y peso quedan en **desconocido** si tu cuenta no tiene esos datos; es lo esperado, por ejemplo si no duermes con el reloj.

### Lo que no funciona

- La **app Mi Fitness** no puede escanear este código. Su escáner solo acepta códigos de vinculación de dispositivos y responde «QR no soportado».
- El **escáner de dispositivos de Xiaomi Home** (añadir dispositivo) tampoco puede, por el mismo motivo. Usa el escáner de cuenta en Ajustes → Cuenta Xiaomi.
- El asistente también enseña un enlace de aprobación como alternativa. Solo funciona en un navegador donde tu cuenta Xiaomi **ya esté iniciada**. Sin esa sesión, Xiaomi devuelve una página de error o JSON en crudo en vez de la pantalla de aprobación.

### Si el código caduca

El código QR vale unos dos minutos. Si caduca antes de aprobar, cancela el asistente y empieza de nuevo desde el paso 2 para obtener uno fresco. No se crea nada hasta que apruebas y pulsas Enviar, así que reintentar no tiene riesgo.

### Reautenticación

La sesión se guarda en la entrada de configuración y se renueva sola cuando se puede, así que los reinicios no piden iniciar sesión otra vez. Si la sesión caduca de verdad, Home Assistant muestra un aviso de reautenticación de Mi Fitness. Ábrelo y repite la misma aprobación por QR; la entrada, el dispositivo y los sensores se quedan como están.

## Sensores

21 sensores, agrupados por lo que enseñan. Los nombres siguen el idioma de tu Home Assistant; la integración viene en inglés, español, alemán, francés, italiano, neerlandés y portugués.

| Sensor | Unidad | Notas |
| --- | --- | --- |
| Pasos hoy | pasos | Total de hoy hasta ahora |
| Distancia hoy | km | Total de hoy hasta ahora |
| Calorías activas hoy | kcal | Total de hoy hasta ahora |
| Minutos activos hoy | min | Puede quedar desconocido hasta que Xiaomi cierre la cifra del día |
| Frecuencia cardíaca | bpm | Última lectura |
| Frecuencia cardíaca en reposo | bpm | Valor en reposo de hoy |
| Frecuencia cardíaca media | bpm | Media de hoy |
| Frecuencia cardíaca máxima | bpm | Máxima de hoy |
| Duración del sueño | min | Último sueño registrado |
| Sueño profundo | min | Fase del último sueño registrado |
| Sueño ligero | min | Fase del último sueño registrado |
| Sueño REM | min | Fase del último sueño registrado |
| Tiempo despierto | min | Fase del último sueño registrado |
| SpO2 | % | Última lectura de oxígeno en sangre |
| Estrés medio | – | Media de hoy |
| Último entrenamiento | fecha y hora | Deporte, duración, distancia, calorías y pulso como atributos |
| Peso | kg | Solo con báscula en la cuenta |
| IMC | kg/m² | Solo con báscula en la cuenta |
| PAI | – | Último índice PAI, si tu dispositivo lo registra |
| VO2max | ml/kg/min | Última estimación de VO2max, si tu dispositivo la registra |
| Última actualización | fecha y hora | Cuándo se leyó la nube por última vez con éxito (diagnóstico) |

Un sensor sin datos en la nube se muestra como **desconocido**, nunca como un cero inventado. La excepción son los totales de hoy (pasos, distancia, calorías y minutos activos): justo después de medianoche, antes de la primera sincronización del día, enseñan 0, porque ese es el total real hasta ese momento.

## ¿Cómo de frescos son los datos?

La integración consulta la nube de Xiaomi cada 20 minutos. Las cifras son tan frescas como la última sincronización de tu reloj con Mi Fitness en el móvil: si el reloj no ha sincronizado, Home Assistant sigue enseñando los últimos valores que tenga Xiaomi. No hay conexión Bluetooth ni datos en tiempo real, ni presencia ni detección de «lo llevo puesto».

## Privacidad

- Sin contraseña: el inicio de sesión se aprueba en tu móvil y la contraseña nunca llega a Home Assistant.
- La sesión guardada funciona como una contraseña de tu cuenta Xiaomi. Vive en la entrada de configuración de Home Assistant, se redacta en los diagnósticos y solo se envía a Xiaomi. Trata las copias de seguridad de tu configuración en consecuencia.
- Los datos de salud van de la nube de Xiaomi a tu Home Assistant. No se envía nada a ningún otro sitio.

## Límites

- API privada y no oficial: Xiaomi puede cambiarla y romper esta integración sin avisar.
- Solo datos de la nube, refrescados cuando Mi Fitness sincroniza. Sin Bluetooth, sin tiempo real, sin presencia.
- La sesión caduca con el tiempo; la reautenticación es la misma aprobación por QR.
- Sueño, SpO2, estrés, PAI, VO2max y entrenamientos solo aparecen si tus dispositivos los registran y Mi Fitness los sincroniza.

## Problemas frecuentes

- **«QR no soportado» en el móvil:** escaneaste con Mi Fitness o con el escáner de dispositivos de Xiaomi Home. Usa Ajustes → Cuenta Xiaomi → icono del escáner.
- **Página de error o JSON en crudo al abrir el enlace:** ese navegador no tiene sesión Xiaomi. Inicia sesión en tu cuenta Xiaomi en ese navegador primero, o usa el código QR.
- **Sensores desconocidos:** comprueba en Mi Fitness que el dato existe y ha sincronizado. Los sensores de sueño quedan desconocidos si no duermes con el reloj.
- **Pasos desactualizados:** abre Mi Fitness, deja que el reloj sincronice y espera al siguiente sondeo de 20 minutos. El sensor Última actualización dice cuándo se leyó la nube por última vez.

## Créditos

Construido sobre trabajo de libre uso, cada pieza con su propia licencia MIT:

- [Jenwein/mifit](https://github.com/Jenwein/mifit): login por QR y lectura de la nube, adaptado dentro de la integración con atribución en vez de una dependencia de PyPI que metería un servidor MCP en Home Assistant.
- [kevinkwee/Mi-Fitness-Sync](https://github.com/kevinkwee/Mi-Fitness-Sync): partes del transporte, el cifrado, el mapa de regiones y el login por QR.
- [batareya16/MiFitnessHass](https://github.com/batareya16/MiFitnessHass): definiciones de sensores y mapeo de datos. Su login con contraseña no se reutiliza.
- [Z-weapon/xiaomi-health](https://github.com/Z-weapon/xiaomi-health): patrones del flujo de configuración por QR.

Atribución completa en [NOTICE](NOTICE).

## Licencia

MIT. Ver [LICENSE](LICENSE).
