#!/bin/sh
# 음식 사진 생성 스크립트 (한 번에 여러 장, 백그라운드 병렬)
# 사용: sh tools/gen_images.sh 1|2|3
set -u
cd "$(dirname "$0")/.." || exit 1
OUT=assets/images
mkdir -p "$OUT"

STYLE="overhead Korean food photography, appetizing, glossy, natural window light, dark rustic wood table, high detail, no text, no watermark"

gen() { # id, prompt
  [ -f "$OUT/$1.jpg" ] && { echo "skip $1"; return; }
  images "$2, $STYLE" --out "$OUT/$1.jpg" > /dev/null 2>&1 && echo "ok $1" || echo "FAIL $1"
}

case "${1:-1}" in
1)
  gen kimchi-jjigae "Korean kimchi stew bubbling in a black stone pot, deep red broth, thick pork belly slices, firm tofu cubes, chopped scallion on top"
  gen dubu-jorim "braised tofu slices with golden seared edges in soy sauce glaze, sliced green chili and scallion, sesame seeds, shallow stainless pan"
  gen tteokbokki "Korean tteokbokki rice cakes and flat fish cake in glossy red gochujang sauce, chopped scallion, wide shallow bowl"
  gen gyeranmari "Korean rolled egg omelette cut into thick slices, bright yellow layers with carrot and scallion flecks, on a white plate"
  gen doenjang-jjigae "Korean soybean paste stew in an earthen pot, tofu, zucchini, potato, enoki mushroom, scallion, gentle bubbling"
  gen eomuk-bokkeum "Korean stir-fried fish cake strips with onion and green chili in glossy soy sesame glaze, small ceramic dish"

  ;;
2)
  gen ganjang-gyeranbap "Korean soy sauce egg rice bowl, hot white rice topped with a runny fried egg, butter melting, soy sauce drizzle, chopped scallion, sesame seeds"
  gen dakbokkeumtang "Korean spicy braised chicken dakbokkeumtang in a big pot, chicken pieces, chunky potatoes and carrots in red sauce, scallion"
  gen sundubu-jjigae "Korean soft tofu stew in a black pot, red spicy broth, silky curdled soft tofu, an egg yolk on top, clams, scallion"
  gen japchae "Korean japchae glass noodles with sliced beef, spinach, carrot, shiitake mushroom, glossy sesame oil sheen"
  gen kimchi-bokkeumbap "Korean kimchi fried rice in a bowl topped with a sunny side up fried egg and seaweed flakes"
  gen sobulgogi "Korean beef bulgogi, thin marinated beef with onion and enoki mushrooms in sweet soy sauce, sesame seeds, sizzling pan"

  ;;
3)
  gen miyeokguk "Korean seaweed soup miyeokguk with sliced beef in a white ceramic bowl, dark green seaweed, clear broth"
  gen myeolchi-bokkeum "Korean stir-fried dried anchovies with mixed nuts and walnuts in shiny syrup glaze, small plate"
  gen janchi-guksu "Korean banquet noodles janchi-guksu in clear anchovy broth, thin wheat noodles, zucchini strips, egg garnish, scallion, big bowl"
  gen gamja-jorim "Korean braised potato chunks in dark soy glaze with sesame seeds and green chili, small bowl"
  gen kongnamul-guk "Korean bean sprout soup with scallion in a white bowl, clear broth, bright bean sprouts"
  gen app-icon "flat minimal mobile app icon, warm orange rounded square background, simple white ceramic bowl with three rising steam curls, centered, no text"

  ;;
esac
