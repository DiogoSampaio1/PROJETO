<template>
  <v-container>
    <v-text-field
        v-model="search"
        label="Pesquisar..."
        prepend-inner-icon="mdi-magnify"
        variant="outlined"
        hide-details
        single-line
      ></v-text-field>
    <v-btn color="primary" @click="openAddDialog">Adicionar Usuário</v-btn>
    <v-data-table
      :headers="headers"
      :items="filteredItems"
      class="elevation-1"
      item-value="id"
      item-key="id"
      :search="search"
    >
      <template v-slot:item.action="{ item }">
        <v-icon small @click="deleteItem(item)">
          mdi-delete
        </v-icon>
      </template>
    </v-data-table>


    <!-- Add Dialog -->
    <v-dialog v-model="addDialog" max-width="500px">
      <v-card>
        <v-card-title>
          <span class="headline">Adicionar Usuário</span>
        </v-card-title>
        <v-card-text>
          <v-form ref="addForm" v-model="addValid" lazy-validation>
            <v-text-field v-model="newItem.user_id" label="Identificação da pessoa" :rules="rules" required></v-text-field>
            <v-text-field v-model="newItem.passphrase" label="Palavra-passe" :rules="rules" required></v-text-field>
            <v-checkbox v-model="newItem.is_admin" :true-value="1" :false-value="0" label="É um Administrador?"></v-checkbox>
          </v-form>
        </v-card-text>
        <v-card-actions>
          <v-spacer></v-spacer>
          <v-btn color="blue darken-1" text @click="closeAddDialog">Cancelar</v-btn>
          <v-btn color="blue darken-1" text @click="saveAdd">Confirmar</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-container>
</template>

<script lang="ts">
import { defineComponent, ref, onMounted, computed } from 'vue';
import axios from 'axios';

interface Users {
  id?: number; // Make ID optional for new entries
  user_id: string;
  passphrase: string;
  is_admin: string;
}

export default defineComponent({
  setup() {
    const headers = ref([
      { text: 'ID do Usuário', value: 'user_id', title: 'ID do Usuário'},
      { text: 'Administrador', value: 'is_admin', title: 'Administrador'},
      { text: 'Actions', value: 'action', sortable: false }
    ]);

    const items = ref<Users[]>([]);
    const search = ref('');
    const dialog = ref(false);
    const addDialog = ref(false);
    const editedItem = ref<Users | null>(null);
    const newItem = ref<Users>({
      user_id: '',
      is_admin: 0,
      passphrase: ''
    });
    const valid = ref(false);
    const addValid = ref(false);

    const rules = [
      (v: any) => !!v || 'Obrigatório',
    ];

    const formTitle = ref('');

    const closeEditDialog = () => {
      dialog.value = false;
    };

    const closeAddDialog = () => {
      addDialog.value = false;
    };

    const saveAdd = () => {
      if (addValid.value && newItem.value) {
        axios.post('http://127.0.0.1:5000/Users', newItem.value)
          .then(response => {
            items.value.push({ ...newItem.value, id: Date.now() });
            closeAddDialog();
          })
          .catch(err => {
            console.error('Axios error:', err);
            if (err.response) { 
              const message = err.response.data.message;

              alert(message);
            }
            else {
              alert('Aconteceu um problema de rede ou outro tipo de falha.');
            }
          });
      }
    };

    const openAddDialog = () => {
      newItem.value = {
        user_id: '',
        is_admin: 0,
        passphrase: ''
      };
      addDialog.value = true;
    };


    const deleteItem = (item: Users) => {
      axios.delete('http://127.0.0.1:5000/Users', {
        params: {
          user_id: item.user_id
        }
      })
      .then(response => {
        const index = items.value.findIndex((i) => i.id === item.id);
        if (index !== -1) {
          items.value.splice(index, 1);
        }
      })
      .catch(err => {
        console.error('Axios error:', err);
        if (err.response) { 
              const message = err.response.data.message;

              alert(message);
            }
            else {
              alert('Aconteceu um problema de rede ou outro tipo de falha.');
            }
      });
    };

    const filteredItems = computed(() => {
      if (!search.value) {
        return items.value;
      }
      return items.value.filter((item) => {
        return Object.values(item).some((value) =>
          String(value).toLowerCase().includes(search.value.toLowerCase())
        );
      });
    });

    onMounted(() => {
      axios.get<Users[]>('http://127.0.0.1:5000/Users')
        .then(response => {
          items.value = response.data.map((item, index) => ({ ...item, id: index + 1 })); // Add unique ID to each item
        })
        .catch(err => {
          console.error('Axios error:', err);
          if (err.response) { 
              const message = err.response.data.message;

              alert(message);
            }
            else {
              alert('Aconteceu um problema de rede ou outro tipo de falha.');
            }
        });
    });

    return {
      headers,
      items,
      search,
      dialog,
      addDialog,
      editedItem,
      newItem,
      valid,
      addValid,
      rules,
      formTitle,
      closeEditDialog,
      closeAddDialog,
      saveAdd,
      openAddDialog,
      deleteItem,
      filteredItems
    };
  }
});
</script>

<style scoped>
.error {
  color: red;
  margin-top: 20px;
}
</style>