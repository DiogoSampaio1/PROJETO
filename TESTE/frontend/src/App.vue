<template>
  <v-app>
    <!-- Topbar -->
    <v-app-bar>
      <v-app-bar-nav-icon @click.stop="drawer = !drawer"></v-app-bar-nav-icon>
      <v-toolbar-title>DUrin</v-toolbar-title>
    </v-app-bar>
    <!-- Sidebar -->
    <v-navigation-drawer v-model="drawer" :location="$vuetify.display.mobile ? 'bottom' : undefined" temporary>
      <v-list>
        <v-list-item link>
          <router-link to="/geral" class="v-list-item">Visão Geral</router-link>
        </v-list-item>
        <v-list-item link>
          <router-link to="/access" class="v-list-item">Accessos</router-link>
        </v-list-item>
        <v-list-item link>
          <router-link to="/rooms" class="v-list-item">Salas</router-link>
        </v-list-item>
        <v-list-item link>
          <router-link to="/people" class="v-list-item">Pessoas</router-link>
        </v-list-item>
        <v-list-item link>
          <router-link to="/group" class="v-list-item">Grupos</router-link>
        </v-list-item>
        <v-list-item link>
          <router-link to="/member" class="v-list-item">Membros de Grupos</router-link>
        </v-list-item>
        <v-list-item link>
          <router-link to="/group_access" class="v-list-item">Acessos de Grupos</router-link>
        </v-list-item>
        <v-list-item link>
          <router-link to="/User" class="v-list-item">Usuários</router-link>
        </v-list-item>
      </v-list>
    </v-navigation-drawer>
    <v-main>
      <router-view></router-view>
    </v-main>
  </v-app>
</template>

<script lang="ts" setup>
import { ref } from 'vue';

const drawer = ref(false);
</script>

<style scoped>
/* Add any additional styling here */
.v-list-item
{
  color: #dfdfdf;
}
</style>