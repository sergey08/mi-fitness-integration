# Mi Fitness for Home Assistant

Unofficial Home Assistant integration that reads your Xiaomi Mi Fitness cloud data and exposes it as sensors: steps, distance, active calories, activity minutes, stand hours, heart rate (latest, resting, daily average and maximum), sleep (duration, stages, bedtime and wake-up time), SpO2, stress, your last workout, weight and BMI when a scale is on the account, and the last sync time.

> **Status: in development.** There is no release yet. The first step is a read test against a European Mi Fitness account to confirm what the cloud returns before building the sensors on top of it.

> **Unofficial.** Not affiliated with, authorized or endorsed by Xiaomi. Xiaomi offers no public API for individuals, so this integration talks to a private cloud API that may change or break at any time. Data arrives when Mi Fitness syncs to the cloud, not in real time and not over Bluetooth. There is no presence or "wearing it" detection. The session expires and will need renewing.

The watch model does not matter: data is read at account level, so whatever your Xiaomi or Redmi devices sync to Mi Fitness is what shows up.

## Planned sensors (v0.1)

- Activity today: steps, distance, active calories, activity minutes, stand hours
- Heart rate: latest, resting, daily average, daily maximum
- Sleep: duration, deep, light, REM, awake, bedtime, wake-up time
- Health: SpO2, daily average stress, weight and BMI when available
- Last workout, with start, duration, distance, calories and heart rate as attributes
- Last sync time

## Credits

Built on free-licensed work, each piece under its own MIT license: [Jenwein/mifit](https://github.com/Jenwein/mifit) for QR login and cloud reading, [batareya16/MiFitnessHass](https://github.com/batareya16/MiFitnessHass) for sensor definitions and data mappings, and [Z-weapon/xiaomi-health](https://github.com/Z-weapon/xiaomi-health) for QR config-flow patterns. See NOTICE for full attribution.

## License

MIT

---

# Mi Fitness para Home Assistant

Integración no oficial de Home Assistant que lee tus datos de la nube de Xiaomi Mi Fitness y los expone como sensores: pasos, distancia, calorías activas, minutos de actividad, horas de pie, pulso (último, en reposo, medio y máximo del día), sueño (duración, fases, hora de acostarse y de levantarse), SpO2, estrés, último entrenamiento, peso e IMC cuando hay una báscula en la cuenta, y hora de la última sincronización.

> **Estado: en desarrollo.** Todavía no hay ninguna versión publicada. El primer paso es una prueba de lectura contra una cuenta europea de Mi Fitness para confirmar qué devuelve la nube antes de construir los sensores encima.

> **No oficial.** Sin afiliación, autorización ni respaldo de Xiaomi. Xiaomi no ofrece API pública para particulares, así que esta integración habla con una API privada de la nube que puede cambiar o romperse en cualquier momento. Los datos llegan cuando Mi Fitness sincroniza con la nube, no en tiempo real ni por Bluetooth. No hay presencia ni detección de «lo llevo puesto». La sesión caduca y tocará renovarla.

El modelo de reloj da igual: los datos se leen a nivel de cuenta, así que aparece lo que tus dispositivos Xiaomi o Redmi sincronicen a Mi Fitness.

## Sensores previstos (v0.1)

- Actividad de hoy: pasos, distancia, calorías activas, minutos de actividad, horas de pie
- Pulso: último, en reposo, medio del día, máximo del día
- Sueño: duración, profundo, ligero, REM, despierto, hora de acostarse, hora de levantarse
- Salud: SpO2, estrés medio del día, peso e IMC cuando estén disponibles
- Último entrenamiento, con inicio, duración, distancia, calorías y pulso como atributos
- Hora de la última sincronización

## Créditos

Construido sobre trabajo de libre uso, cada pieza con su propia licencia MIT: [Jenwein/mifit](https://github.com/Jenwein/mifit) para el login por QR y la lectura de la nube, [batareya16/MiFitnessHass](https://github.com/batareya16/MiFitnessHass) para las definiciones de sensores y el mapeo de datos, y [Z-weapon/xiaomi-health](https://github.com/Z-weapon/xiaomi-health) para los patrones del flujo de configuración por QR. Atribución completa en NOTICE.

## Licencia

MIT
