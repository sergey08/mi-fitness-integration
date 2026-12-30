"""Mi Fitness sensors."""

from __future__ import annotations

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    PERCENTAGE,
    UnitOfEnergy,
    UnitOfLength,
    UnitOfMass,
    UnitOfTime,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import MiFitnessCoordinator

# key, unit, device_class, state_class, icon, entity_category
SENSORS = [
    # No native unit: the step unit is a word, so it comes from the
    # unit_of_measurement translation in each language.
    ("steps_today", None, None, SensorStateClass.TOTAL_INCREASING, "mdi:shoe-print", None),
    ("distance_today", UnitOfLength.KILOMETERS, SensorDeviceClass.DISTANCE, SensorStateClass.TOTAL_INCREASING, "mdi:map-marker-distance", None),
    ("active_calories_today", UnitOfEnergy.KILO_CALORIE, None, SensorStateClass.TOTAL_INCREASING, "mdi:fire", None),
    ("activity_minutes_today", UnitOfTime.MINUTES, SensorDeviceClass.DURATION, SensorStateClass.TOTAL_INCREASING, "mdi:timer-outline", None),
    ("heart_rate_latest", "bpm", None, SensorStateClass.MEASUREMENT, "mdi:heart-pulse", None),
    ("heart_rate_resting", "bpm", None, SensorStateClass.MEASUREMENT, "mdi:heart-outline", None),
    ("heart_rate_average", "bpm", None, SensorStateClass.MEASUREMENT, "mdi:heart", None),
    ("heart_rate_max", "bpm", None, SensorStateClass.MEASUREMENT, "mdi:heart-plus", None),
    ("last_read", None, SensorDeviceClass.TIMESTAMP, None, "mdi:cloud-check-outline", "diagnostic"),
    ("sleep_duration", UnitOfTime.MINUTES, SensorDeviceClass.DURATION, SensorStateClass.MEASUREMENT, "mdi:sleep", None),
    ("sleep_deep", UnitOfTime.MINUTES, SensorDeviceClass.DURATION, SensorStateClass.MEASUREMENT, "mdi:bed", None),
    ("sleep_light", UnitOfTime.MINUTES, SensorDeviceClass.DURATION, SensorStateClass.MEASUREMENT, "mdi:bed-outline", None),
    ("sleep_rem", UnitOfTime.MINUTES, SensorDeviceClass.DURATION, SensorStateClass.MEASUREMENT, "mdi:eye-outline", None),
    ("sleep_awake", UnitOfTime.MINUTES, SensorDeviceClass.DURATION, SensorStateClass.MEASUREMENT, "mdi:alarm", None),
    ("spo2", PERCENTAGE, None, SensorStateClass.MEASUREMENT, "mdi:blood-bag", None),
    ("stress_average", None, None, SensorStateClass.MEASUREMENT, "mdi:emoticon-outline", None),
    ("last_workout", None, SensorDeviceClass.TIMESTAMP, None, "mdi:run", None),
    ("weight", UnitOfMass.KILOGRAMS, SensorDeviceClass.WEIGHT, SensorStateClass.MEASUREMENT, "mdi:scale-bathroom", None),
    ("bmi", "kg/m²", None, SensorStateClass.MEASUREMENT, "mdi:human", None),
    ("pai", None, None, SensorStateClass.MEASUREMENT, "mdi:chart-line", None),
    ("vo2max", "ml/kg/min", None, SensorStateClass.MEASUREMENT, "mdi:lungs", None),
]


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: MiFitnessCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        MiFitnessSensor(coordinator, entry, *definition) for definition in SENSORS
    )


class MiFitnessSensor(CoordinatorEntity, SensorEntity):
    """One Mi Fitness figure; unknown when the cloud has no data."""

    _attr_has_entity_name = True

    def __init__(self, coordinator, entry, key, unit, device_class, state_class, icon, category):
        super().__init__(coordinator)
        self._key = key
        self._attr_translation_key = key
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_native_unit_of_measurement = unit
        self._attr_device_class = device_class
        self._attr_state_class = state_class
        self._attr_icon = icon
        if category:
            from homeassistant.const import EntityCategory

            self._attr_entity_category = EntityCategory(category)
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Mi Fitness",
            manufacturer="Xiaomi",
            entry_type=DeviceEntryType.SERVICE,
        )

    @property
    def native_value(self):
        if not self.coordinator.data:
            return None
        return self.coordinator.data.get(self._key)

    @property
    def extra_state_attributes(self):
        if self._key == "last_workout" and self.coordinator.data:
            return self.coordinator.data.get("last_workout_attrs") or None
        if self._key == "heart_rate_latest" and self.coordinator.data:
            at = self.coordinator.data.get("heart_rate_latest_at")
            return {"measured_at": at.isoformat()} if at else None
        if self._key == "sleep_duration" and self.coordinator.data:
            date = self.coordinator.data.get("sleep_date")
            return {"date": date} if date else None
        return None
