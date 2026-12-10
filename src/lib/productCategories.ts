export const FLOORING_OPTIONS = [
  { value: 'Any', materials: [] },
  { value: 'Tile', materials: ['Ceramic', 'Stone', 'Mosaic'] },
  { value: 'Wood', materials: ['Oak', 'Maple', 'Walnut', 'Bamboo'] },
  { value: 'Vinyl', materials: ['Vinyl'] },
  { value: 'Laminate', materials: ['High Gloss', 'Textured', 'Water Resistant'] },
  { value: 'Carpet', materials: ['Nylon', 'Polyester', 'Wool'] },
];

export const CATEGORY_OPTIONS = {
  look: [
    { value: 'antiqued', label: 'Antiqued' },
    { value: 'rustic', label: 'Rustic' },
  ],
  texture: [
    { value: 'hand-scraped', label: 'Hand-scraped' },
    { value: 'sanded', label: 'Sanded' },
    { value: 'textured', label: 'Textured' },
  ],
  finish: [
    { value: 'glossy', label: 'Glossy' },
    { value: 'honed', label: 'Honed' },
    { value: 'matte', label: 'Matte' },
    { value: 'natural', label: 'Natural' },
    { value: 'polished', label: 'Polished' },
    { value: 'satin', label: 'Satin' },
  ],
  edge: [
    { value: 'beveled', label: 'Beveled' },
    { value: 'chiseled', label: 'Chiseled' },
    { value: 'rectified', label: 'Rectified' },
  ],
};
