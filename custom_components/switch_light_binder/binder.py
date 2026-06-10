"""Core state synchronization logic for a single switch/light binding."""

from __future__ import annotations

import asyncio
import logging
from collections import deque

from homeassistant.const import (
    ATTR_ENTITY_ID,
    SERVICE_TURN_OFF,
    SERVICE_TURN_ON,
    STATE_OFF,
    STATE_ON,
)
from homeassistant.core import (
    CALLBACK_TYPE,
    Context,
    Event,
    EventStateChangedData,
    HomeAssistant,
    callback,
)
from homeassistant.helpers.event import async_track_state_change_event

_LOGGER = logging.getLogger(__name__)


class SwitchLightBinder:
    """Keep a light and its bound switches in the same on/off state.

    Any member of the binding may change state (UI, automation, or a
    physical button press); the remaining members are driven to match.
    Service calls issued by the binder carry a context the binder
    remembers, so the resulting state change events are ignored instead
    of echoing back and forth.
    """

    def __init__(
        self, hass: HomeAssistant, light_entity_id: str, switch_entity_ids: list[str]
    ) -> None:
        self.hass = hass
        self.light_entity_id = light_entity_id
        self.switch_entity_ids = list(switch_entity_ids)
        # Starts paused; the Enabled switch entity turns syncing on once it
        # has restored its previous state, so a paused binding never syncs
        # during the startup window before the restore lands.
        self.enabled = False
        self._unsub: CALLBACK_TYPE | None = None
        self._own_context_ids: deque[str] = deque(maxlen=128)
        self._sync_lock = asyncio.Lock()

    @property
    def entity_ids(self) -> list[str]:
        """All entities that are part of this binding."""
        return [self.light_entity_id, *self.switch_entity_ids]

    @callback
    def async_start(self) -> None:
        """Subscribe to state changes for all bound entities."""
        self._unsub = async_track_state_change_event(
            self.hass, self.entity_ids, self._handle_state_event
        )

    @callback
    def async_stop(self) -> None:
        """Stop tracking state changes."""
        if self._unsub is not None:
            self._unsub()
            self._unsub = None

    def set_enabled(self, enabled: bool) -> None:
        """Enable or disable synchronization."""
        self.enabled = enabled
        if enabled:
            self.hass.async_create_task(self.async_sync_from_light())

    async def async_sync_from_light(self) -> None:
        """Drive every switch to the light's current state."""
        if not self.enabled:
            return
        state = self.hass.states.get(self.light_entity_id)
        if state is not None and state.state in (STATE_ON, STATE_OFF):
            await self._async_apply(state.state, source=self.light_entity_id)

    @callback
    def _handle_state_event(self, event: Event[EventStateChangedData]) -> None:
        if not self.enabled:
            return
        if event.context.id in self._own_context_ids:
            return

        new_state = event.data["new_state"]
        old_state = event.data["old_state"]
        if new_state is None or new_state.state not in (STATE_ON, STATE_OFF):
            return
        if old_state is None or old_state.state not in (STATE_ON, STATE_OFF):
            # The entity just appeared (startup, reload) or came back from
            # unavailable. Its state may be stale, so it must not drive the
            # binding; realign everything from the light instead.
            self.hass.async_create_task(self.async_sync_from_light())
            return
        # Attribute-only updates (e.g. brightness) keep the same state.
        if old_state.state == new_state.state:
            return

        self.hass.async_create_task(
            self._async_apply(new_state.state, source=event.data["entity_id"])
        )

    async def _async_apply(self, state: str, source: str) -> None:
        """Call turn_on/turn_off on every member except the source.

        Members that already report the target state are commanded anyway:
        the state machine can lag behind in-flight commands (a slow device
        still confirming a previous sync), and skipping based on it can
        leave the binding permanently desynced. The calls are idempotent.
        """
        async with self._sync_lock:
            # The binding may have been paused while this sync was queued.
            if not self.enabled:
                return
            context = Context()
            self._own_context_ids.append(context.id)
            service = SERVICE_TURN_ON if state == STATE_ON else SERVICE_TURN_OFF

            pending: list[tuple[str, asyncio.Task]] = []
            for entity_id in self.entity_ids:
                if entity_id == source:
                    continue
                current = self.hass.states.get(entity_id)
                if current is None or current.state not in (STATE_ON, STATE_OFF):
                    # Missing or unavailable; it is realigned when it returns.
                    continue
                pending.append(
                    (
                        entity_id,
                        self.hass.async_create_task(
                            self.hass.services.async_call(
                                entity_id.split(".")[0],
                                service,
                                {ATTR_ENTITY_ID: entity_id},
                                blocking=True,
                                context=context,
                            )
                        ),
                    )
                )

            if not pending:
                return

            results = await asyncio.gather(
                *(task for _, task in pending), return_exceptions=True
            )
            for (entity_id, _), result in zip(pending, results, strict=True):
                if isinstance(result, Exception):
                    _LOGGER.error(
                        "Failed to %s %s while syncing binding for %s: %s",
                        service,
                        entity_id,
                        self.light_entity_id,
                        result,
                    )
                else:
                    _LOGGER.debug(
                        "Synced %s to %s (triggered by %s)", entity_id, state, source
                    )
