/** Arayuz metinleri ve veritabanindan gelen Ingilizce degerlerin Turkce karsiliklari */

export const listeDurumu = {
  plan_to_watch: 'İzlenecek',
  watching: 'İzliyorum',
  completed: 'Tamamlandı',
  dropped: 'Bırakıldı',
  on_hold: 'Beklemede',
}

export const animeDurumu = {
  'Finished Airing': 'Yayın tamamlandı',
  'Currently Airing': 'Yayında',
  'Not yet aired': 'Henüz yayınlanmadı',
}

export const animeFormat = {
  TV: 'TV',
  Movie: 'Film',
  OVA: 'OVA',
  ONA: 'ONA',
  Special: 'Özel',
  Music: 'Müzik',
}

export const sezonAdi = {
  winter: 'Kış',
  spring: 'İlkbahar',
  summer: 'Yaz',
  fall: 'Sonbahar',
}

export const turAdi = {
  Action: 'Aksiyon',
  Adventure: 'Macera',
  Comedy: 'Komedi',
  Drama: 'Dram',
  Fantasy: 'Fantastik',
  Horror: 'Korku',
  Mystery: 'Gizem',
  Romance: 'Romantik',
  'Sci-Fi': 'Bilim kurgu',
  'Slice of Life': 'Gündelik hayat',
  Sports: 'Spor',
  Supernatural: 'Doğaüstü',
  Thriller: 'Gerilim',
  Psychological: 'Psikolojik',
  'Award Winning': 'Ödüllü',
  Suspense: 'Gerilim (suspense)',
}

export const ingestDurumu = {
  running: 'Çalışıyor',
  success: 'Başarılı',
  failed: 'Başarısız',
}

export const islemTipi = {
  create: 'Oluşturma',
  update: 'Güncelleme',
  delete: 'Silme',
  restore: 'Geri alma',
}

export const varlikAdi = {
  anime: 'Anime',
  genre: 'Tür',
  studio: 'Stüdyo',
  episode: 'Bölüm',
  season: 'Sezon',
  anime_season: 'Anime-sezon',
}

export function trListeDurumu(state) {
  return listeDurumu[state] || state
}

export function trAnimeDurumu(status) {
  return animeDurumu[status] || status
}

export function trAnimeFormat(type) {
  return animeFormat[type] || type
}

export function trSezon(name) {
  return sezonAdi[name] || name
}

export function trTur(name) {
  return turAdi[name] || name
}

export function trIngest(status) {
  return ingestDurumu[status] || status
}

export function trIslem(action) {
  return islemTipi[action] || action
}

export function trVarlik(entity) {
  return varlikAdi[entity] || entity
}
