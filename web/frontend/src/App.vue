<script setup>
import { RouterLink, RouterView } from 'vue-router'
import { merkliste } from './merkliste.js'
</script>

<template>
  <header class="kopfleiste">
    <RouterLink to="/" class="logo">Paper-Archiv · AssetManagement_Literatur</RouterLink>
    <nav>
      <RouterLink to="/">Suche</RouterLink>
      <RouterLink to="/merkliste">Merkliste ({{ merkliste.ids.length }})</RouterLink>
    </nav>
  </header>
  <RouterView />
</template>
