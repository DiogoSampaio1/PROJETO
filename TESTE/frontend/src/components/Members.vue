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
    <v-btn color="primary" @click="openAddDialog">Adicionar Membro</v-btn>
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
          <span class="headline">Adicionar Membro</span>
        </v-card-title>
        <v-card-text>
          <v-form ref="addForm" v-model="addValid" lazy-validation>
            <v-text-field v-model="newItem.ist_number" label="Número IST" :rules="rules" required></v-text-field>
            <v-text-field v-model="newItem.group_name" label="Nome do Grupo" :rules="rules" required></v-text-field>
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

interface Member {
  ist_number: string;
  name: string;
  group_name: string;
}

export default defineComponent({
  setup() {
    const headers = ref([
      { text: 'Número IST', value: 'ist_number', title: 'Número IST'},
      { text: 'Nome', value: 'name', title: 'Nome'},
      { text: 'Nome do Grupo', value: 'group_name', title: 'Nome do Grupo'},
      { text: 'Actions', value: 'action', sortable: false }
    ]);

    const items = ref<Member[]>([]);
    const search = ref('');
    const dialog = ref(false);
    const addDialog = ref(false);
    const editedItem = ref<Member | null>(null);
    const newItem = ref<Member>({
      ist_number: '',
      name: '',
      group_name: ''
    });
    const valid = ref(false);
    const addValid = ref(false);

    const rules = [
      (v: any) => !!v || 'Obrigatório',
    ];

    const formTitle = ref('');

    const closeAddDialog = () => {
      addDialog.value = false;
    };


    const saveAdd = () => {
      if (addValid.value && newItem.value) {
        axios.post('http://127.0.0.1:5000/member', newItem.value)
          .then(response => {
            items.value.push({ ...newItem.value });
            closeAddDialog();
          })
          .catch(err => {
            console.error('Axios error:', err);
            //Verify if error has an answer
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
        ist_number: '',
        name: '',
        group_name: ''
      };
      addDialog.value = true;
    };

    const editItem = (item: Member) => {
      editedItem.value = { ...item };
      formTitle.value = 'Editar Membro';
      dialog.value = true;
    };

    const deleteItem = (item: Member) => {
      axios.delete('http://127.0.0.1:5000/member', {
        params: {
          ist_number: item.ist_number,
          group_name: item.group_name
        }
      })
      .then(response => {
        // Remover o item deletado do array na interface do usuário
        const index = items.value.findIndex(i => i.ist_number === item.ist_number && i.group_name === item.group_name);
        if (index !== -1) {
          items.value.splice(index, 1); // Remove o item do array
        }
      })
      .catch(err => {
        console.error('Axios error:', err);
        if (err.response) {
          const message = err.response.data.message;

          alert(message);
        }
        else {
          alert('Aconteceu um problema de rede ou outro tipo de falha');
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
      axios.get<Member[]>('http://127.0.0.1:5000/member')
        .then(response => {
          items.value = response.data; // Use data directly from the response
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
      closeAddDialog,
      saveAdd,
      openAddDialog,
      editItem,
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