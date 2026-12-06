from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.ap_brief_info_vo import ApBriefInfoVO


T = TypeVar("T", bound="ClientLockToApSettingDup")


@_attrs_define
class ClientLockToApSettingDup:
    """Client lock to ap setting.

    Attributes:
        enable (bool | Unset): Lock to AP enable.
        aps (list[ApBriefInfoVO] | Unset): AP name and MAC info list.
    """

    enable: bool | Unset = UNSET
    aps: list[ApBriefInfoVO] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        enable = self.enable

        aps: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.aps, Unset):
            aps = []
            for aps_item_data in self.aps:
                aps_item = aps_item_data.to_dict()
                aps.append(aps_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if enable is not UNSET:
            field_dict["enable"] = enable
        if aps is not UNSET:
            field_dict["aps"] = aps

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.ap_brief_info_vo import ApBriefInfoVO

        d = dict(src_dict)
        enable = d.pop("enable", UNSET)

        _aps = d.pop("aps", UNSET)
        aps: list[ApBriefInfoVO] | Unset = UNSET
        if _aps is not UNSET:
            aps = []
            for aps_item_data in _aps:
                aps_item = ApBriefInfoVO.from_dict(aps_item_data)

                aps.append(aps_item)

        client_lock_to_ap_setting_dup = cls(
            enable=enable,
            aps=aps,
        )

        client_lock_to_ap_setting_dup.additional_properties = d
        return client_lock_to_ap_setting_dup

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
