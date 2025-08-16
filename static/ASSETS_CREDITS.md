# PROYECTO IRIS - Assets Profesionales y Créditos

## 📸 Ilustraciones Profesionales

### Popsy Illustrations (Licencia MIT)
- **Fuente**: https://illustrations.popsy.co/
- **Licencia**: MIT License - Uso comercial y personal permitido
- **Assets utilizados**:
  - `leadership.svg` - Ilustración de liderazgo para la página principal
  - `team-collaboration.svg` - Colaboración en equipo para el wizard de coaching
  - `thinking.svg` - Procesamiento e inteligencia para estados de carga
  - `success.svg` - Éxito y logros (preloader)
  - `growth.svg` - Crecimiento profesional (preloader)

### Unsplash API
- **Fuente**: https://unsplash.com/
- **Licencia**: Unsplash License - Uso gratuito para cualquier propósito
- **Notas**: Se puede integrar dinámicamente para fotografías de personas en contextos profesionales

## 🎨 Tipografías (Google Fonts)

### Inter
- **Fuente**: https://fonts.google.com/specimen/Inter
- **Licencia**: SIL Open Font License
- **Uso**: Fuente principal para texto de interfaz y cuerpo
- **Pesos**: 300, 400, 500, 600, 700

### Poppins
- **Fuente**: https://fonts.google.com/specimen/Poppins
- **Licencia**: SIL Open Font License
- **Uso**: Fuente para títulos y elementos destacados
- **Pesos**: 400, 500, 600, 700

## 🎯 Íconos

### Font Awesome (Versión Free)
- **Fuente**: https://fontawesome.com/
- **Licencia**: Font Awesome Free License
- **Uso**: Íconos de interfaz, navegación y funcionalidades
- **Categorías utilizadas**:
  - Interfaz: fa-user, fa-crown, fa-lock, fa-home
  - Coaching: fa-brain, fa-chart-line, fa-user-shield
  - Acciones: fa-copy, fa-download, fa-microphone, fa-volume-up
  - Estados: fa-check-circle, fa-exclamation-circle, fa-info-circle

## 🎨 Paleta de Colores Profesional

### Colores Principales (Corporate Wellness + Tech Startup)
- **Iris Blue**: `#2563EB` - Confianza y profesionalismo
- **Iris Navy**: `#1E3A8A` - Autoridad y estabilidad
- **Iris Orange**: `#EA580C` - Energía y motivación
- **Iris Green**: `#16A34A` - Crecimiento y bienestar
- **Iris Teal**: `#0D9488` - Equilibrio y armonía
- **Iris Purple**: `#7C3AED` - Creatividad e innovación
- **Iris Warm**: `#F59E0B` - Optimismo y calidez

### Colores de Sistema
- **Iris Dark**: `#1F2937` - Fondo principal (modo oscuro)
- **Iris Darker**: `#0F172A` - Fondo más profundo

## 📱 Optimizaciones Implementadas

### Lazy Loading
- Todas las imágenes utilizan `loading="lazy"`
- Preloader de assets críticos en JavaScript
- Sistema de fallback para imágenes no disponibles

### Fallback System
- Placeholder SVG elegante generado dinámicamente
- Manejo de errores de carga de assets
- Degradación elegante en navegadores antiguos

### Performance
- Fuentes cargadas de forma optimizada con `display=swap`
- CSS minificado y optimizado
- Compresión de assets automática

## 🔧 Implementación Técnica

### Assets Dinámicos
```javascript
// Preloader de ilustraciones profesionales
const professionalAssets = [
    'https://illustrations.popsy.co/amber/leadership.svg',
    'https://illustrations.popsy.co/amber/team-collaboration.svg',
    'https://illustrations.popsy.co/amber/thinking.svg'
];
```

### Sistema de Fallback
```javascript
// Placeholder SVG generado para casos de error
img.src = 'data:image/svg+xml;base64,[base64-encoded-placeholder]';
```

## 📋 Checklist de Compliance

- ✅ Todas las fuentes de assets están documentadas
- ✅ Licencias verificadas para uso comercial
- ✅ Sistema de fallback implementado
- ✅ Optimización de carga implementada
- ✅ Consistencia visual mantenida
- ✅ Accesibilidad considerada en alt-text

## 🚀 Futuras Mejoras

### APIs Potenciales
- **Pexels API**: Para fotografías adicionales de bienestar corporativo
- **Freepik API**: Para ilustraciones complementarias
- **Heroicons**: Para íconos SVG adicionales

### Optimizaciones Pendientes
- Implementación de WebP con fallback a PNG/SVG
- CDN para assets estáticos
- Compresión adicional de assets

---

**Nota**: Todos los assets utilizados en PROYECTO IRIS son gratuitos y están licenciados para uso comercial. Se recomienda verificar las licencias periódicamente en caso de cambios en los términos de servicio.