import maplibregl, { type Map as MapLibreMap, type Marker } from "maplibre-gl";
import { useEffect, useRef, useState } from "react";
import { formatPrice } from "../../lib/format";
import type { Cafe } from "../../types/cafe";

interface Props {
  cafes: Cafe[];
  selectedCafe: Cafe | null;
  onSelect: (cafe: Cafe) => void;
}

export function CafeMap({ cafes, selectedCafe, onSelect }: Props) {
  const containerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<MapLibreMap | null>(null);
  const markersRef = useRef<Marker[]>([]);
  const onSelectRef = useRef(onSelect);
  const [locationMessage, setLocationMessage] = useState("");

  useEffect(() => {
    onSelectRef.current = onSelect;
  }, [onSelect]);

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;
    mapRef.current = new maplibregl.Map({
      container: containerRef.current,
      center: [106.77, 10.855],
      zoom: 12,
      style: {
        version: 8,
        sources: {
          osm: {
            type: "raster",
            tiles: ["https://tile.openstreetmap.org/{z}/{x}/{y}.png"],
            tileSize: 256,
            attribution:
              '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
          },
        },
        layers: [{ id: "osm", type: "raster", source: "osm" }],
      },
    });
    mapRef.current.addControl(new maplibregl.NavigationControl(), "top-right");
    return () => {
      mapRef.current?.remove();
      mapRef.current = null;
    };
  }, []);

  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;
    markersRef.current.forEach((marker) => marker.remove());
    const removeListeners: (() => void)[] = [];
    markersRef.current = cafes.map((cafe) => {
      const markerElement = document.createElement("button");
      markerElement.type = "button";
      markerElement.className = "cafe-marker";
      markerElement.setAttribute("aria-label", `Chọn ${cafe.name}`);
      const selectCafe = () => onSelectRef.current(cafe);
      markerElement.addEventListener("click", selectCafe);
      removeListeners.push(() =>
        markerElement.removeEventListener("click", selectCafe),
      );

      const popupContent = document.createElement("div");
      const name = document.createElement("strong");
      name.textContent = cafe.name;
      const price = document.createElement("span");
      price.textContent = formatPrice(cafe.price_min, cafe.price_max);
      const detailLink = document.createElement("a");
      detailLink.href = `/cafes/${encodeURIComponent(cafe.slug)}`;
      detailLink.textContent = "Xem chi tiết";
      popupContent.append(
        name,
        document.createElement("br"),
        price,
        document.createElement("br"),
        detailLink,
      );
      const popup = new maplibregl.Popup({ offset: 18 }).setDOMContent(
        popupContent,
      );
      return new maplibregl.Marker({ element: markerElement })
        .setLngLat([cafe.longitude, cafe.latitude])
        .setPopup(popup)
        .addTo(map);
    });
    return () => {
      removeListeners.forEach((removeListener) => removeListener());
      markersRef.current.forEach((marker) => marker.remove());
      markersRef.current = [];
    };
  }, [cafes]);

  useEffect(() => {
    if (selectedCafe && mapRef.current) {
      mapRef.current.flyTo({
        center: [selectedCafe.longitude, selectedCafe.latitude],
        zoom: 15,
        essential: true,
      });
    }
  }, [selectedCafe]);

  const locateUser = () => {
    if (!navigator.geolocation) {
      setLocationMessage("Trình duyệt không hỗ trợ định vị.");
      return;
    }
    setLocationMessage("Đang lấy vị trí...");
    navigator.geolocation.getCurrentPosition(
      ({ coords }) => {
        mapRef.current?.flyTo({
          center: [coords.longitude, coords.latitude],
          zoom: 14,
        });
        setLocationMessage("Đã tìm thấy vị trí của bạn.");
      },
      () =>
        setLocationMessage(
          "Không thể lấy vị trí. Bạn vẫn có thể dùng bản đồ bình thường.",
        ),
      { enableHighAccuracy: true, timeout: 8000 },
    );
  };

  return (
    <div className="relative h-full min-h-[420px] overflow-hidden rounded-3xl border border-stone-200 bg-coffee-100 shadow-card">
      <div ref={containerRef} className="absolute inset-0" aria-label="Bản đồ quán cafe" />
      <button
        type="button"
        onClick={locateUser}
        aria-label="Lấy vị trí hiện tại"
        className="absolute bottom-4 left-4 z-10 rounded-xl bg-white px-3 py-2 text-sm font-bold text-coffee-900 shadow-lg hover:bg-coffee-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-coffee-500"
      >
        ◎ Vị trí của tôi
      </button>
      {locationMessage && (
        <p
          role="status"
          className="absolute bottom-16 left-4 z-10 max-w-xs rounded-lg bg-coffee-900/90 px-3 py-2 text-xs text-white"
        >
          {locationMessage}
        </p>
      )}
    </div>
  );
}

export default CafeMap;
