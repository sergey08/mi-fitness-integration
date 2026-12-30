# Mi Fitness for Home Assistant

Unofficial Home Assistant integration that reads your Xiaomi Mi Fitness cloud data and exposes it as sensors: steps, distance, active calories, activity minutes, heart rate (latest, resting, daily average and maximum), sleep (duration and stages), SpO2, stress, your last workout, and weight and BMI when a scale is on the account.

> **Status: beta.** Version 0.1.0-beta.5 is a prerelease for testing. Install it from the Marketplace with beta versions shown, picking exactly v0.1.0-beta.5. There is no stable release yet.

> **Unofficial.** Not affiliated with, authorized or endorsed by Xiaomi. Xiaomi offers no public API for individuals, so this integration talks to a private cloud API that may change or break at any time. Data arrives when Mi Fitness syncs to the cloud, not in real time and not over Bluetooth. There is no presence or "wearing it" detection. The session is renewed automatically when possible; when it truly expires, Home Assistant asks you to sign in again.

The watch model does not matter: data is read at account level, so whatever your Xiaomi or Redmi devices sync to Mi Fitness is what shows up.

## Install

1. In Home Assistant, open the Marketplace, add `sergey08/mi-fitness-integration` as a custom repository (category: integration) if it is not listed yet, and show beta versions from the page menu.
2. Download **Mi Fitness** v0.1.0-beta.5 and restart Home Assistant.
3. Add the **Mi Fitness** integration. Leave the country empty unless your Xiaomi account belongs to another country than the one chosen in Mi Fitness.
4. Open Home Assistant on a computer or another screen and scan the QR code with your phone's account scanner: Settings → Xiaomi Account → scanner icon, then approve. The Mi Fitness app and the Xiaomi Home device scanner cannot read this account code. Alternatively, open the approval link in a browser where your Xiaomi account is already signed in. Then press Submit. Your password is not asked for or stored.

Sensors with no cloud data show as unknown, never as an invented zero. If you do not sleep with the watch, the sleep sensors stay unknown.

## Sensors

- Activity today: steps, distance, active calories, activity minutes
- Heart rate: latest, resting, daily average, daily maximum
- Sleep: duration, deep, light, REM, awake
- Health: SpO2, daily average stress, weight and BMI when available
- Last workout, with sport, duration, distance, calories and heart rate as attributes
- Last update: when the cloud was last read successfully

Data is polled every 20 minutes.

## Credits

Built on free-licensed work, each piece under its own MIT license: [Jenwein/mifit](https://github.com/Jenwein/mifit) for QR login and cloud reading (adapted inside the integration, with attribution, instead of a PyPI dependency that would drag an MCP server into Home Assistant), [batareya16/MiFitnessHass](https://github.com/batareya16/MiFitnessHass) for sensor definitions and data mappings, and [Z-weapon/xiaomi-health](https://github.com/Z-weapon/xiaomi-health) for QR config-flow patterns. See NOTICE for full attribution.

## License

MIT

---

# Mi Fitness para Home Assistant

Integración no oficial de Home Assistant que lee tus datos de la nube de Xiaomi Mi Fitness y los expone como sensores: pasos, distancia, calorías activas, minutos de actividad, pulso (último, en reposo, medio y máximo del día), sueño (duración y fases), SpO2, estrés, último entrenamiento, y peso e IMC cuando hay una báscula en la cuenta.

> **Estado: beta.** La versión 0.1.0-beta.5 es una prerelease para probar. Instálala desde el Marketplace mostrando las versiones beta y eligiendo exactamente v0.1.0-beta.5. Todavía no hay versión estable.

> **No oficial.** Sin afiliación, autorización ni respaldo de Xiaomi. Xiaomi no ofrece API pública para particulares, así que esta integración habla con una API privada de la nube que puede cambiar o romperse en cualquier momento. Los datos llegan cuando Mi Fitness sincroniza con la nube, no en tiempo real ni por Bluetooth. No hay presencia ni detección de «lo llevo puesto». La sesión se renueva sola cuando se puede; cuando caduca de verdad, Home Assistant te pide iniciar sesión otra vez.

El modelo de reloj da igual: los datos se leen a nivel de cuenta, así que aparece lo que tus dispositivos Xiaomi o Redmi sincronicen a Mi Fitness.

## Instalación

1. En Home Assistant, abre el Marketplace, añade `sergey08/mi-fitness-integration` como repositorio personalizado (categoría: integración) si aún no aparece, y muestra las versiones beta desde el menú de la página.
2. Descarga **Mi Fitness** v0.1.0-beta.5 y reinicia Home Assistant.
3. Añade la integración **Mi Fitness**. Deja el país vacío salvo que tu cuenta Xiaomi sea de otro país distinto al elegido en Mi Fitness.
4. Abre Home Assistant en el ordenador u otra pantalla y escanea el código QR con el escáner de cuenta del móvil: Ajustes → Cuenta Xiaomi → icono del escáner, y aprueba. La app Mi Fitness y el escáner de dispositivos de Xiaomi Home no pueden leer este código de cuenta. Como alternativa, abre el enlace de aprobación en un navegador donde tu cuenta Xiaomi ya esté iniciada. Después pulsa Enviar. No se pide ni se guarda tu contraseña.

Los sensores sin datos en la nube se muestran como desconocidos, nunca como un cero inventado. Si no duermes con el reloj, los sensores de sueño quedarán desconocidos.

## Sensores

- Actividad de hoy: pasos, distancia, calorías activas, minutos de actividad
- Pulso: último, en reposo, medio del día, máximo del día
- Sueño: duración, profundo, ligero, REM, despierto
- Salud: SpO2, estrés medio del día, peso e IMC cuando estén disponibles
- Último entrenamiento, con deporte, duración, distancia, calorías y pulso como atributos
- Última actualización: cuándo se leyó la nube por última vez con éxito

Los datos se consultan cada 20 minutos.

## Créditos

Construido sobre trabajo de libre uso, cada pieza con su propia licencia MIT: [Jenwein/mifit](https://github.com/Jenwein/mifit) para el login por QR y la lectura de la nube (adaptado dentro de la integración, con atribución, en vez de una dependencia de PyPI que metería un servidor MCP en Home Assistant), [batareya16/MiFitnessHass](https://github.com/batareya16/MiFitnessHass) para las definiciones de sensores y el mapeo de datos, y [Z-weapon/xiaomi-health](https://github.com/Z-weapon/xiaomi-health) para los patrones del flujo de configuración por QR. Atribución completa en NOTICE.

## Licencia

MIT
