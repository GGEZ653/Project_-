/**
 * ระบบจัดการแผนที่พื้นหลัง (OpenStreetMap + Keyless Fallback), เส้นขอบเขตจังหวัดพิษณุโลก,
 * พจนานุกรมค้นหาสถานที่สำคัญในจังหวัดพิษณุโลก, แถบแจ้งเตือน Toast และการย่อขนาดรูปภาพก่อนอัปโหลด
 */
(function () {
    const FALLBACK_SESSION_KEY = 'osm_tile_fallback_v2';
    const BOUNDARY_CACHE_KEY = 'plk_boundary_geojson_v2';

    try { localStorage.removeItem('plk_boundary_geojson_v1'); } catch (e) {}

    // พจนานุกรมคำย่อและสถานที่สำคัญยอดนิยมในจังหวัดพิษณุโลก
    const PHITSANULOK_LANDMARKS = [
        { aliases: ['มน', 'มน.', 'ม.น.', 'ม.นเรศวร', 'ม นเรศวร', 'มหาวิทยาลัยนเรศวร', 'nu'], query: 'มหาวิทยาลัยนเรศวร', lat: 16.7480, lng: 100.1919 },
        { aliases: ['รพ.มน', 'รพ มน', 'รพ.ม.นเรศวร', 'โรงพยาบาลมหาวิทยาลัยนเรศวร'], query: 'โรงพยาบาลมหาวิทยาลัยนเรศวร', lat: 16.7438, lng: 100.1951 },
        { aliases: ['ราชภัฏ', 'มรพส', 'มรพส.', 'ม.ราชภัฏ', 'พิบูลสงคราม', 'ทะเลแก้ว', 'psru'], query: 'มหาวิทยาลัยราชภัฏพิบูลสงคราม', lat: 16.8294, lng: 100.2096 },
        { aliases: ['เทคโน', 'ราชมงคล', 'มทร', 'มทร.', 'มทร.ล้านนา', 'บ้านกร่าง'], query: 'มหาวิทยาลัยเทคโนโลยีราชมงคลล้านนา พิษณุโลก', lat: 16.8550, lng: 100.2982 },
        { aliases: ['วัดใหญ่', 'วัดพระศรี', 'วัดพระศรีรัตนมหาธาตุ', 'หลวงพ่อพุทธชินราช'], query: 'วัดพระศรีรัตนมหาธาตุวรมหาวิหาร', lat: 16.8236, lng: 100.2624 },
        { aliases: ['วัดนางพญา'], query: 'วัดนางพญา พิษณุโลก', lat: 16.8221, lng: 100.2627 },
        { aliases: ['วัดจันทร์ตะวันตก', 'วัดจันทร์'], query: 'วัดจันทร์ตะวันตก พิษณุโลก', lat: 16.8095, lng: 100.2546 },
        { aliases: ['วัดจันทร์ตะวันออก'], query: 'วัดจันทร์ตะวันออก พิษณุโลก', lat: 16.8102, lng: 100.2591 },
        { aliases: ['เซ็นทรัล', 'เซ็นทรัลพิดโลก', 'เซ็นทรัลพิษณุโลก', 'central'], query: 'เซ็นทรัล พิษณุโลก', lat: 16.8398, lng: 100.2312 },
        { aliases: ['บิ๊กซี', 'big c', 'bigc'], query: 'บิ๊กซี พิษณุโลก', lat: 16.8195, lng: 100.2793 },
        { aliases: ['โลตัส', 'โลตัสท่าทอง', 'lotus'], query: 'โลตัส พิษณุโลก', lat: 16.7942, lng: 100.2215 },
        { aliases: ['โลตัสโคกช้าง', 'โลตัส 2'], query: 'โลตัส พิษณุโลก โคกช้าง', lat: 16.8188, lng: 100.3050 },
        { aliases: ['บขส', 'บขส.', 'บขส 1', 'บขส.1', 'ขนส่งเก่า'], query: 'สถานีขนส่งผู้โดยสารจังหวัดพิษณุโลก', lat: 16.8194, lng: 100.2764 },
        { aliases: ['บขส 2', 'บขส.2', 'บขส ใหม่', 'ขนส่งใหม่', 'สี่แยกอินโดจีน', 'อินโดจีน'], query: 'สถานีขนส่งผู้โดยสารจังหวัดพิษณุโลก แห่งที่ 2', lat: 16.8142, lng: 100.3208 },
        { aliases: ['สนามบิน', 'สนามบินพิดโลก', 'ท่าอากาศยาน', 'ท่าอากาศยานพิษณุโลก', 'airport'], query: 'ท่าอากาศยานพิษณุโลก', lat: 16.7829, lng: 100.2791 },
        { aliases: ['สถานีรถไฟ', 'รถไฟ', 'รถไฟพิดโลก', 'สถานีรถไฟพิษณุโลก'], query: 'สถานีรถไฟพิษณุโลก', lat: 16.8174, lng: 100.2652 },
        { aliases: ['รพ.พุทธ', 'รพ พุทธ', 'พุทธชินราช', 'โรงพยาบาลพุทธชินราช'], query: 'โรงพยาบาลพุทธชินราช พิษณุโลก', lat: 16.8105, lng: 100.2636 },
        { aliases: ['สวนชมน่าน', 'ชมน่าน'], query: 'สวนชมน่านเฉลิมพระเกียรติ', lat: 16.8208, lng: 100.2606 },
        { aliases: ['สวนเฉลิมพระเกียรติ', 'เรือนแพ'], query: 'สวนเฉลิมพระเกียรติ พิษณุโลก', lat: 16.8035, lng: 100.2755 },
        { aliases: ['ตลาดบ้านคลอง', 'บ้านคลอง'], query: 'บ้านคลอง เมืองพิษณุโลก', lat: 16.8278, lng: 100.2447 },
        { aliases: ['ตลาดร่วมใจ', 'ตลาดสถานีรถไฟ'], query: 'ตลาดร่วมใจ พิษณุโลก', lat: 16.8152, lng: 100.2643 },
        { aliases: ['ตลาดทรัพย์อนันต์', 'ทรัพย์อนันต์'], query: 'ทรัพย์อนันต์ พิษณุโลก', lat: 16.8248, lng: 100.2785 },
        { aliases: ['วังทอง', 'อ.วังทอง'], query: 'อำเภอวังทอง พิษณุโลก', lat: 16.8170, lng: 100.4310 },
        { aliases: ['บางระกำ', 'อ.บางระกำ'], query: 'อำเภอบางระกำ พิษณุโลก', lat: 16.7570, lng: 100.1180 },
        { aliases: ['บางกระทุ่ม', 'อ.บางกระทุ่ม'], query: 'อำเภอบางกระทุ่ม พิษณุโลก', lat: 16.5740, lng: 100.3040 },
        { aliases: ['พรหมพิราม', 'อ.พรหมพิราม'], query: 'อำเภอพรหมพิราม พิษณุโลก', lat: 16.9880, lng: 100.2050 },
        { aliases: ['วัดโบสถ์', 'อ.วัดโบสถ์'], query: 'อำเภอวัดโบสถ์ พิษณุโลก', lat: 16.9760, lng: 100.3340 },
        { aliases: ['นครไทย', 'อ.นครไทย'], query: 'อำเภอนครไทย พิษณุโลก', lat: 17.1010, lng: 100.8380 },
        { aliases: ['ชาติตระการ', 'อ.ชาติตระการ'], query: 'อำเภอชาติตระการ พิษณุโลก', lat: 17.2760, lng: 100.6010 },
        { aliases: ['เนินมะปราง', 'อ.เนินมะปราง'], query: 'อำเภอเนินมะปราง พิษณุโลก', lat: 16.5590, lng: 100.6410 }
    ];

    function normalizeAliasKey(str) {
        return String(str || '').trim().toLowerCase().replace(/\s+/g, ' ');
    }

    function findLandmarkMatch(rawQuery) {
        const key = normalizeAliasKey(rawQuery);
        const keyNoDot = key.replace(/\./g, '');
        if (!key) return null;
        for (let i = 0; i < PHITSANULOK_LANDMARKS.length; i++) {
            const item = PHITSANULOK_LANDMARKS[i];
            for (let j = 0; j < item.aliases.length; j++) {
                const alias = normalizeAliasKey(item.aliases[j]);
                if (alias === key || alias.replace(/\./g, '') === keyNoDot) {
                    return item;
                }
            }
        }
        for (let i = 0; i < PHITSANULOK_LANDMARKS.length; i++) {
            const item = PHITSANULOK_LANDMARKS[i];
            for (let j = 0; j < item.aliases.length; j++) {
                const alias = normalizeAliasKey(item.aliases[j]);
                if (alias.length >= 4 && key.indexOf(alias) !== -1) {
                    return item;
                }
            }
        }
        return null;
    }

    /**
     * แถบแจ้งเตือน Toast กลางสำหรับทุกหน้า (สร้าง DOM อัตโนมัติหากหน้าเว็บยังไม่มี #toast-notice)
     */
    let sharedToastTimer = null;
    window.showAppToast = function (message, isError) {
        let toast = document.getElementById('toast-notice');
        if (!toast) {
            toast = document.createElement('div');
            toast.id = 'toast-notice';
            toast.setAttribute('role', 'status');
            toast.setAttribute('aria-live', 'polite');
            toast.style.cssText = [
                'position:fixed', 'bottom:22px', 'left:50%',
                'transform:translateX(-50%) translateY(14px)',
                'padding:10px 18px', 'border-radius:999px',
                'font-size:0.88rem', 'font-weight:500',
                'box-shadow:0 6px 20px rgba(0,0,0,0.22)',
                'opacity:0', 'pointer-events:none',
                'transition:opacity 0.22s ease, transform 0.22s ease',
                'z-index:3000', 'max-width:90vw', 'text-align:center'
            ].join(';');
            document.body.appendChild(toast);
        }
        toast.textContent = message;
        toast.style.backgroundColor = isError ? '#991B1B' : '#2D3436';
        toast.style.color = '#FFFFFF';
        if (toast.classList.contains('toast-notice')) {
            toast.classList.add('show');
        } else {
            toast.style.opacity = '1';
            toast.style.transform = 'translateX(-50%) translateY(0)';
        }
        if (sharedToastTimer) clearTimeout(sharedToastTimer);
        sharedToastTimer = setTimeout(function () {
            if (toast.classList.contains('toast-notice')) {
                toast.classList.remove('show');
            } else {
                toast.style.opacity = '0';
                toast.style.transform = 'translateX(-50%) translateY(14px)';
            }
        }, 2600);
    };

    /**
     * ค้นหาพิกัดสถานที่ในจังหวัดพิษณุโลก รองรับทั้งคำย่อท้องถิ่น (เช่น มน., วัดใหญ่, มรพส., บขส.) และ OpenStreetMap Nominatim
     */
    window.searchPhitsanulokPlace = async function (rawQuery) {
        const cleaned = String(rawQuery || '').trim();
        if (!cleaned) {
            window.showAppToast('กรุณาพิมพ์ชื่อสถานที่ที่ต้องการค้นหา', true);
            return null;
        }

        const matched = findLandmarkMatch(cleaned);
        const searchTerm = matched ? matched.query : cleaned;

        try {
            const url = 'https://nominatim.openstreetmap.org/search?q=' +
                encodeURIComponent(searchTerm + ' พิษณุโลก') +
                '&countrycodes=th&format=json&limit=3';
            const res = await fetch(url, { referrerPolicy: 'strict-origin-when-cross-origin' });
            if (res.ok) {
                const data = await res.json();
                if (data && data.length > 0) {
                    return {
                        lat: parseFloat(data[0].lat),
                        lng: parseFloat(data[0].lon),
                        label: matched ? matched.query : (data[0].name || cleaned)
                    };
                }
            }
        } catch (err) {
            if (matched) {
                return { lat: matched.lat, lng: matched.lng, label: matched.query };
            }
            window.showAppToast('ระบบค้นหาสถานที่มีปัญหาการเชื่อมต่อ กรุณาลองใหม่หรือปักหมุดบนแผนที่', true);
            return null;
        }

        if (matched) {
            return { lat: matched.lat, lng: matched.lng, label: matched.query };
        }

        window.showAppToast('ไม่พบสถานที่ "' + cleaned + '" ใน จ.พิษณุโลก ลองระบุชื่อตำบล/อำเภอ หรือแตะปักหมุดบนแผนที่', true);
        return null;
    };

    /**
     * ย่อขนาดรูปภาพถ่ายความละเอียดสูงฝั่งเบราว์เซอร์ก่อนอัปโหลด (ช่วยให้ส่งผ่านเน็ตมือถือและ Tunnel เร็วขึ้นมาก)
     */
    window.compressImageFile = function (file, maxDim, quality) {
        maxDim = maxDim || 1280;
        quality = quality || 0.82;

        return new Promise(function (resolve) {
            if (!file || !file.type || file.type.indexOf('image/') !== 0) {
                return resolve(file);
            }
            // ไม่บีบอัดไฟล์ GIF เพื่อรักษาภาพเคลื่อนไหว และข้ามไฟล์ที่มีขนาดเล็กอยู่แล้ว (< 350 KB)
            if (file.type === 'image/gif' || file.size <= 350 * 1024) {
                return resolve(file);
            }

            const img = new Image();
            const objUrl = URL.createObjectURL(file);

            img.onload = function () {
                URL.revokeObjectURL(objUrl);
                let w = img.naturalWidth || img.width;
                let h = img.naturalHeight || img.height;
                if (!w || !h) return resolve(file);

                if (w > maxDim || h > maxDim) {
                    if (w >= h) {
                        h = Math.round((h * maxDim) / w);
                        w = maxDim;
                    } else {
                        w = Math.round((w * maxDim) / h);
                        h = maxDim;
                    }
                }

                try {
                    const canvas = document.createElement('canvas');
                    canvas.width = w;
                    canvas.height = h;
                    const ctx = canvas.getContext('2d');
                    ctx.drawImage(img, 0, 0, w, h);

                    const outType = file.type === 'image/webp' ? 'image/webp' : 'image/jpeg';
                    const outExt = outType === 'image/webp' ? '.webp' : '.jpg';
                    const baseName = (file.name || 'pet_photo').replace(/\.[^.]+$/, '');

                    canvas.toBlob(function (blob) {
                        if (!blob || blob.size >= file.size) {
                            return resolve(file);
                        }
                        try {
                            const compressed = new File([blob], baseName + outExt, {
                                type: outType,
                                lastModified: Date.now()
                            });
                            resolve(compressed);
                        } catch (e) {
                            blob.name = baseName + outExt;
                            resolve(blob);
                        }
                    }, outType, quality);
                } catch (err) {
                    resolve(file);
                }
            };

            img.onerror = function () {
                URL.revokeObjectURL(objUrl);
                resolve(file);
            };

            img.src = objUrl;
        });
    };

    function isSharedTunnelHost() {
        const host = (window.location && window.location.hostname || '').toLowerCase();
        return (
            host.endsWith('.devtunnels.ms') ||
            host.endsWith('.ngrok-free.app') ||
            host.endsWith('.ngrok.io') ||
            host.endsWith('.trycloudflare.com')
        );
    }

    function extractPolygons(geom) {
        if (!geom || !geom.type || !geom.coordinates) return null;
        if (geom.type === 'Polygon') return [geom.coordinates];
        if (geom.type === 'MultiPolygon') return geom.coordinates;
        return null;
    }

    function isRealPhitsanulokGeometry(geom) {
        const polys = extractPolygons(geom);
        if (!polys) return false;
        let maxLat = -90;
        for (let i = 0; i < polys.length; i++) {
            const ring = polys[i] && polys[i][0];
            if (!ring) continue;
            for (let j = 0; j < ring.length; j++) {
                if (ring[j] && ring[j][1] > maxLat) maxLat = ring[j][1];
            }
        }
        return maxLat >= 17.50;
    }

    window.setupResilientMapTiles = function (map, options) {
        const opts = options || {};

        const osmStandard = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
            maxZoom: 19,
            referrerPolicy: 'origin',
            attribution: '&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a> contributors'
        });

        const osmHot = L.tileLayer('https://{s}.tile.openstreetmap.fr/hot/{z}/{x}/{y}.png', {
            subdomains: 'abc',
            maxZoom: 19,
            referrerPolicy: 'origin',
            attribution: '&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a> contributors, Tiles style by HOT'
        });

        const esriStreet = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}', {
            maxZoom: 18,
            attribution: 'Tiles &copy; Esri &mdash; Source: Esri, HERE, Garmin, OpenStreetMap contributors'
        });

        let activeLayer = null;
        let switchedToFallback = false;

        function activateLayer(nextLayer) {
            if (activeLayer === nextLayer) return;
            if (activeLayer && map.hasLayer(activeLayer)) {
                map.removeLayer(activeLayer);
            }
            activeLayer = nextLayer;
            activeLayer.addTo(map);
        }

        function switchToHotFallback() {
            if (switchedToFallback) return;
            switchedToFallback = true;
            try { sessionStorage.setItem(FALLBACK_SESSION_KEY, '1'); } catch (e) {}
            if (activeLayer === osmStandard) {
                activateLayer(osmHot);
            }
        }

        let preferFallback = isSharedTunnelHost();
        try {
            if (sessionStorage.getItem(FALLBACK_SESSION_KEY) === '1') {
                preferFallback = true;
            }
        } catch (e) {}

        if (preferFallback) {
            switchedToFallback = true;
            activateLayer(osmHot);
        } else {
            activateLayer(osmStandard);
            osmStandard.on('tileerror', switchToHotFallback);

            fetch('https://tile.openstreetmap.org/11/1594/940.png', {
                method: 'GET',
                mode: 'cors',
                cache: 'no-store',
                referrerPolicy: 'origin'
            })
                .then(function (res) {
                    if (!res.ok) switchToHotFallback();
                })
                .catch(function () {
                    switchToHotFallback();
                });
        }

        osmHot.on('tileerror', function () {
            if (activeLayer === osmHot) {
                activateLayer(esriStreet);
            }
        });

        if (opts.showLayerControl !== false) {
            const baseMaps = {
                'OpenStreetMap (HOT - รองรับ Tunnel)': osmHot,
                'OpenStreetMap (มาตรฐาน)': osmStandard,
                'แผนที่ถนนสำรอง (Esri)': esriStreet
            };
            L.control.layers(baseMaps, null, {
                position: opts.layerControlPosition || 'topright',
                collapsed: true
            }).addTo(map);
        }

        return { osmStandard: osmStandard, osmHot: osmHot, esriStreet: esriStreet };
    };

    window.loadPhitsanulokBoundary = function (map, options) {
        const opts = options || {};
        const apiBase = opts.apiBase || '';
        const withMask = opts.withMask !== false;

        function renderGeometry(geom) {
            const polygons = extractPolygons(geom);
            if (!polygons) return false;

            L.geoJSON(geom, {
                style: { color: 'purple', weight: 3, fill: false },
                interactive: false
            }).addTo(map);

            if (withMask) {
                const maskCoords = [[[90, -180], [90, 180], [-90, 180], [-90, -180]]];
                if (geom.type === 'Polygon') {
                    maskCoords.push(geom.coordinates[0].map(function (c) { return [c[1], c[0]]; }));
                } else if (geom.type === 'MultiPolygon') {
                    geom.coordinates.forEach(function (poly) {
                        maskCoords.push(poly[0].map(function (c) { return [c[1], c[0]]; }));
                    });
                }
                L.polygon(maskCoords, {
                    stroke: false,
                    fillColor: '#000000',
                    fillOpacity: 0.5,
                    interactive: false
                }).addTo(map);
            }

            if (typeof opts.onPolygonsLoaded === 'function') {
                opts.onPolygonsLoaded(polygons);
            }
            return true;
        }

        try {
            const cached = localStorage.getItem(BOUNDARY_CACHE_KEY);
            if (cached) {
                const parsed = JSON.parse(cached);
                if (isRealPhitsanulokGeometry(parsed) && renderGeometry(parsed)) {
                    return Promise.resolve();
                }
            }
        } catch (e) {}

        let fallbackLocalGeom = null;
        return fetch(apiBase + '/api/boundary')
            .then(function (res) { return res.json(); })
            .then(function (data) {
                if (data && data.status === 'success' && data.geometry) {
                    if (isRealPhitsanulokGeometry(data.geometry)) {
                        try { localStorage.setItem(BOUNDARY_CACHE_KEY, JSON.stringify(data.geometry)); } catch (e) {}
                        renderGeometry(data.geometry);
                        return true;
                    }
                    fallbackLocalGeom = data.geometry;
                }
                return false;
            })
            .catch(function () { return false; })
            .then(function (loadedRealFromServer) {
                if (loadedRealFromServer) return;

                const controller = typeof AbortController !== 'undefined' ? new AbortController() : null;
                const timer = controller ? setTimeout(function () { controller.abort(); }, 15000) : null;

                return fetch('https://nominatim.openstreetmap.org/search?state=Phitsanulok&country=Thailand&polygon_geojson=1&polygon_threshold=0.0006&format=json', {
                    referrerPolicy: 'strict-origin-when-cross-origin',
                    signal: controller ? controller.signal : undefined
                })
                    .then(function (res) {
                        if (timer) clearTimeout(timer);
                        if (!res.ok) throw new Error('Nominatim HTTP ' + res.status);
                        return res.json();
                    })
                    .then(function (items) {
                        if (items && items.length > 0 && items[0].geojson) {
                            try { localStorage.setItem(BOUNDARY_CACHE_KEY, JSON.stringify(items[0].geojson)); } catch (e) {}
                            if (renderGeometry(items[0].geojson)) return;
                        }
                        if (fallbackLocalGeom) renderGeometry(fallbackLocalGeom);
                    })
                    .catch(function (err) {
                        if (timer) clearTimeout(timer);
                        if (fallbackLocalGeom) renderGeometry(fallbackLocalGeom);
                        else console.error('ไม่สามารถโหลดขอบเขตจังหวัดพิษณุโลกได้:', err);
                    });
            });
    };
})();
