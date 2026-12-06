// Auto-generated. Do not edit.
#include <R.h>
#include <Rmath.h>
#include <R_ext/Boolean.h>
#include <R_ext/Rdynload.h>
#include <Rdefines.h>
#include <Rinternals.h>
#include <R_ext/Complex.h>

#include "convert.h"
#include "convert_elements.h"
#include "Ropendp.h"
#include "opendp.h"
#include "opendp_extras.h"
#include "ownership.h"


static SEXP domains___atom_domain_get_bounds_closed_exec(void *data) {
    SEXP domain = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(domain);
    PROTECT(log);

    AnyDomain * c_domain = sexp_to_anydomainptr(domain);

    // Call library function.
    FfiResult_____AnyObject _result = opendp_domains___atom_domain_get_bounds_closed(c_domain);

    UNPROTECT(2);
    if(_result.tag == Err_____AnyObject)
        return(extract_error(_result.err));
    AnyObject* _return_value = _result.ok;
    return(owned_anyobjectptr_to_sexp(_return_value));
}

SEXP domains___atom_domain_get_bounds_closed(
    SEXP domain, SEXP log
) {
    SEXP args[] = {domain, log};
    return opendp_with_scope(domains___atom_domain_get_bounds_closed_exec, args);
}


static SEXP domains___atom_domain_nan_exec(void *data) {
    SEXP domain = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(domain);
    PROTECT(log);

    AnyDomain * c_domain = sexp_to_anydomainptr(domain);

    // Call library function.
    FfiResult_____AnyObject _result = opendp_domains___atom_domain_nan(c_domain);

    UNPROTECT(2);
    if(_result.tag == Err_____AnyObject)
        return(extract_error(_result.err));
    AnyObject* _return_value = _result.ok;
    return(owned_anyobjectptr_to_sexp(_return_value));
}

SEXP domains___atom_domain_nan(
    SEXP domain, SEXP log
) {
    SEXP args[] = {domain, log};
    return opendp_with_scope(domains___atom_domain_nan_exec, args);
}


static SEXP domains___domain_equal_exec(void *data) {
    SEXP left = ((SEXP *)data)[0];
    SEXP right = ((SEXP *)data)[1];
    SEXP log = ((SEXP *)data)[2];
    // Convert arguments to c types.
    PROTECT(left);
    PROTECT(right);
    PROTECT(log);

    AnyDomain * c_left = sexp_to_anydomainptr(left);
    AnyDomain * c_right = sexp_to_anydomainptr(right);

    // Call library function.
    FfiResult_____c_bool _result = opendp_domains___domain_equal(c_left, c_right);

    UNPROTECT(3);
    if(_result.tag == Err_____c_bool)
        return(extract_error(_result.err));
    c_bool* _return_value = _result.ok;
    return(boolptr_to_sexp(_return_value));
}

SEXP domains___domain_equal(
    SEXP left, SEXP right, SEXP log
) {
    SEXP args[] = {left, right, log};
    return opendp_with_scope(domains___domain_equal_exec, args);
}


static SEXP domains___extrinsic_domain_descriptor_exec(void *data) {
    SEXP domain = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(domain);
    PROTECT(log);

    AnyDomain * c_domain = sexp_to_anydomainptr(domain);

    // Call library function.
    FfiResult_____ExtrinsicObject _result = opendp_domains___extrinsic_domain_descriptor(c_domain);

    UNPROTECT(2);
    if(_result.tag == Err_____ExtrinsicObject)
        return(extract_error(_result.err));
    ExtrinsicObject* _return_value = _result.ok;
    return(owned_extrinsic_object_to_sexp(_return_value));
}

SEXP domains___extrinsic_domain_descriptor(
    SEXP domain, SEXP log
) {
    SEXP args[] = {domain, log};
    return opendp_with_scope(domains___extrinsic_domain_descriptor_exec, args);
}


static SEXP domains___member_exec(void *data) {
    SEXP this = ((SEXP *)data)[0];
    SEXP val = ((SEXP *)data)[1];
    SEXP T_val = ((SEXP *)data)[2];
    SEXP log = ((SEXP *)data)[3];
    // Convert arguments to c types.
    PROTECT(this);
    PROTECT(val);
    PROTECT(T_val);
    PROTECT(log);

    char * c_T_val = rt_to_string(T_val);
    AnyDomain * c_this = sexp_to_anydomainptr(this);
    AnyObject * c_val = sexp_to_anyobjectptr_temp(val, T_val);

    // Call library function.
    FfiResult_____c_bool _result = opendp_domains___member(c_this, c_val);

    UNPROTECT(4);
    if(_result.tag == Err_____c_bool)
        return(extract_error(_result.err));
    c_bool* _return_value = _result.ok;
    return(boolptr_to_sexp(_return_value));
}

SEXP domains___member(
    SEXP this, SEXP val, SEXP T_val, SEXP log
) {
    SEXP args[] = {this, val, T_val, log};
    return opendp_with_scope(domains___member_exec, args);
}


static SEXP domains___option_domain_get_element_domain_exec(void *data) {
    SEXP option_domain = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(option_domain);
    PROTECT(log);

    AnyDomain * c_option_domain = sexp_to_anydomainptr(option_domain);

    // Call library function.
    FfiResult_____AnyDomain _result = opendp_domains___option_domain_get_element_domain(c_option_domain);

    UNPROTECT(2);
    if(_result.tag == Err_____AnyDomain)
        return(extract_error(_result.err));
    AnyDomain* _return_value = _result.ok;
    return(anydomainptr_to_sexp(_return_value, log));
}

SEXP domains___option_domain_get_element_domain(
    SEXP option_domain, SEXP log
) {
    SEXP args[] = {option_domain, log};
    return opendp_with_scope(domains___option_domain_get_element_domain_exec, args);
}


static SEXP domains___vector_domain_get_element_domain_exec(void *data) {
    SEXP vector_domain = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(vector_domain);
    PROTECT(log);

    AnyDomain * c_vector_domain = sexp_to_anydomainptr(vector_domain);

    // Call library function.
    FfiResult_____AnyDomain _result = opendp_domains___vector_domain_get_element_domain(c_vector_domain);

    UNPROTECT(2);
    if(_result.tag == Err_____AnyDomain)
        return(extract_error(_result.err));
    AnyDomain* _return_value = _result.ok;
    return(anydomainptr_to_sexp(_return_value, log));
}

SEXP domains___vector_domain_get_element_domain(
    SEXP vector_domain, SEXP log
) {
    SEXP args[] = {vector_domain, log};
    return opendp_with_scope(domains___vector_domain_get_element_domain_exec, args);
}


static SEXP domains___vector_domain_get_size_exec(void *data) {
    SEXP vector_domain = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(vector_domain);
    PROTECT(log);

    AnyDomain * c_vector_domain = sexp_to_anydomainptr(vector_domain);

    // Call library function.
    FfiResult_____AnyObject _result = opendp_domains___vector_domain_get_size(c_vector_domain);

    UNPROTECT(2);
    if(_result.tag == Err_____AnyObject)
        return(extract_error(_result.err));
    AnyObject* _return_value = _result.ok;
    return(owned_anyobjectptr_to_sexp(_return_value));
}

SEXP domains___vector_domain_get_size(
    SEXP vector_domain, SEXP log
) {
    SEXP args[] = {vector_domain, log};
    return opendp_with_scope(domains___vector_domain_get_size_exec, args);
}


static SEXP domains__atom_domain_exec(void *data) {
    SEXP bounds = ((SEXP *)data)[0];
    SEXP nan = ((SEXP *)data)[1];
    SEXP T = ((SEXP *)data)[2];
    SEXP T_bounds = ((SEXP *)data)[3];
    SEXP T_nan = ((SEXP *)data)[4];
    SEXP log = ((SEXP *)data)[5];
    // Convert arguments to c types.
    PROTECT(bounds);
    PROTECT(nan);
    PROTECT(T);
    PROTECT(T_bounds);
    PROTECT(T_nan);
    PROTECT(log);

    char * c_T = rt_to_string(T);
    char * c_T_bounds = rt_to_string(T_bounds);
    char * c_T_nan = rt_to_string(T_nan);
    AnyObject * c_bounds = sexp_to_anyobjectptr_temp(bounds, T_bounds);
    AnyObject * c_nan = sexp_to_anyobjectptr_temp(nan, T_nan);

    // Call library function.
    FfiResult_____AnyDomain _result = opendp_domains__atom_domain(c_bounds, c_nan, c_T);

    UNPROTECT(6);
    if(_result.tag == Err_____AnyDomain)
        return(extract_error(_result.err));
    AnyDomain* _return_value = _result.ok;
    return(anydomainptr_to_sexp(_return_value, log));
}

SEXP domains__atom_domain(
    SEXP bounds, SEXP nan, SEXP T, SEXP T_bounds, SEXP T_nan, SEXP log
) {
    SEXP args[] = {bounds, nan, T, T_bounds, T_nan, log};
    return opendp_with_scope(domains__atom_domain_exec, args);
}


static SEXP domains__bitvector_domain_exec(void *data) {
    SEXP max_weight = ((SEXP *)data)[0];
    SEXP size = ((SEXP *)data)[1];
    SEXP T_max_weight = ((SEXP *)data)[2];
    SEXP T_size = ((SEXP *)data)[3];
    SEXP log = ((SEXP *)data)[4];
    // Convert arguments to c types.
    PROTECT(max_weight);
    PROTECT(size);
    PROTECT(T_max_weight);
    PROTECT(T_size);
    PROTECT(log);

    char * c_T_max_weight = rt_to_string(T_max_weight);
    char * c_T_size = rt_to_string(T_size);
    AnyObject * c_max_weight = sexp_to_anyobjectptr_temp(max_weight, T_max_weight);
    AnyObject * c_size = sexp_to_anyobjectptr_temp(size, T_size);

    // Call library function.
    FfiResult_____AnyDomain _result = opendp_domains__bitvector_domain(c_max_weight, c_size);

    UNPROTECT(5);
    if(_result.tag == Err_____AnyDomain)
        return(extract_error(_result.err));
    AnyDomain* _return_value = _result.ok;
    return(anydomainptr_to_sexp(_return_value, log));
}

SEXP domains__bitvector_domain(
    SEXP max_weight, SEXP size, SEXP T_max_weight, SEXP T_size, SEXP log
) {
    SEXP args[] = {max_weight, size, T_max_weight, T_size, log};
    return opendp_with_scope(domains__bitvector_domain_exec, args);
}


static SEXP domains__domain_carrier_type_exec(void *data) {
    SEXP this = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(this);
    PROTECT(log);

    AnyDomain * c_this = sexp_to_anydomainptr(this);

    // Call library function.
    FfiResult_____c_char _result = opendp_domains__domain_carrier_type(c_this);

    UNPROTECT(2);
    if(_result.tag == Err_____c_char)
        return(extract_error(_result.err));
    c_char* _return_value = _result.ok;
    return(charptr_to_sexp(_return_value));
}

SEXP domains__domain_carrier_type(
    SEXP this, SEXP log
) {
    SEXP args[] = {this, log};
    return opendp_with_scope(domains__domain_carrier_type_exec, args);
}


static SEXP domains__domain_debug_exec(void *data) {
    SEXP this = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(this);
    PROTECT(log);

    AnyDomain * c_this = sexp_to_anydomainptr(this);

    // Call library function.
    FfiResult_____c_char _result = opendp_domains__domain_debug(c_this);

    UNPROTECT(2);
    if(_result.tag == Err_____c_char)
        return(extract_error(_result.err));
    c_char* _return_value = _result.ok;
    return(charptr_to_sexp(_return_value));
}

SEXP domains__domain_debug(
    SEXP this, SEXP log
) {
    SEXP args[] = {this, log};
    return opendp_with_scope(domains__domain_debug_exec, args);
}


static SEXP domains__domain_type_exec(void *data) {
    SEXP this = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(this);
    PROTECT(log);

    AnyDomain * c_this = sexp_to_anydomainptr(this);

    // Call library function.
    FfiResult_____c_char _result = opendp_domains__domain_type(c_this);

    UNPROTECT(2);
    if(_result.tag == Err_____c_char)
        return(extract_error(_result.err));
    c_char* _return_value = _result.ok;
    return(charptr_to_sexp(_return_value));
}

SEXP domains__domain_type(
    SEXP this, SEXP log
) {
    SEXP args[] = {this, log};
    return opendp_with_scope(domains__domain_type_exec, args);
}


static SEXP domains__map_domain_exec(void *data) {
    SEXP key_domain = ((SEXP *)data)[0];
    SEXP value_domain = ((SEXP *)data)[1];
    SEXP log = ((SEXP *)data)[2];
    // Convert arguments to c types.
    PROTECT(key_domain);
    PROTECT(value_domain);
    PROTECT(log);

    AnyDomain * c_key_domain = sexp_to_anydomainptr(key_domain);
    AnyDomain * c_value_domain = sexp_to_anydomainptr(value_domain);

    // Call library function.
    FfiResult_____AnyDomain _result = opendp_domains__map_domain(c_key_domain, c_value_domain);

    UNPROTECT(3);
    if(_result.tag == Err_____AnyDomain)
        return(extract_error(_result.err));
    AnyDomain* _return_value = _result.ok;
    return(anydomainptr_to_sexp(_return_value, log));
}

SEXP domains__map_domain(
    SEXP key_domain, SEXP value_domain, SEXP log
) {
    SEXP args[] = {key_domain, value_domain, log};
    return opendp_with_scope(domains__map_domain_exec, args);
}


static SEXP domains__option_domain_exec(void *data) {
    SEXP element_domain = ((SEXP *)data)[0];
    SEXP D = ((SEXP *)data)[1];
    SEXP log = ((SEXP *)data)[2];
    // Convert arguments to c types.
    PROTECT(element_domain);
    PROTECT(D);
    PROTECT(log);

    char * c_D = rt_to_string(D);
    AnyDomain * c_element_domain = sexp_to_anydomainptr(element_domain);

    // Call library function.
    FfiResult_____AnyDomain _result = opendp_domains__option_domain(c_element_domain, c_D);

    UNPROTECT(3);
    if(_result.tag == Err_____AnyDomain)
        return(extract_error(_result.err));
    AnyDomain* _return_value = _result.ok;
    return(anydomainptr_to_sexp(_return_value, log));
}

SEXP domains__option_domain(
    SEXP element_domain, SEXP D, SEXP log
) {
    SEXP args[] = {element_domain, D, log};
    return opendp_with_scope(domains__option_domain_exec, args);
}


static SEXP domains__user_domain_exec(void *data) {
    SEXP identifier = ((SEXP *)data)[0];
    SEXP member = ((SEXP *)data)[1];
    SEXP descriptor = ((SEXP *)data)[2];
    SEXP T_member = ((SEXP *)data)[3];
    SEXP log = ((SEXP *)data)[4];
    // Convert arguments to c types.
    PROTECT(identifier);
    PROTECT(member);
    PROTECT(descriptor);
    PROTECT(T_member);
    PROTECT(log);

    char * c_T_member = rt_to_string(T_member);
    char * c_identifier = Rf_isNull(identifier) ? NULL : (char *)CHAR(STRING_ELT(identifier, 0));
    CallbackFn c_member = sexp_to_callbackfn(member, c_T_member);
    ExtrinsicObject * c_descriptor = sexp_to_extrinsicobjectptr(descriptor);

    // Call library function.
    FfiResult_____AnyDomain _result = opendp_domains__user_domain(c_identifier, &c_member, c_descriptor);

    UNPROTECT(5);
    if(_result.tag == Err_____AnyDomain)
        return(extract_error(_result.err));
    AnyDomain* _return_value = _result.ok;
    return(anydomainptr_to_sexp(_return_value, log));
}

SEXP domains__user_domain(
    SEXP identifier, SEXP member, SEXP descriptor, SEXP T_member, SEXP log
) {
    SEXP args[] = {identifier, member, descriptor, T_member, log};
    return opendp_with_scope(domains__user_domain_exec, args);
}


static SEXP domains__vector_domain_exec(void *data) {
    SEXP atom_domain = ((SEXP *)data)[0];
    SEXP size = ((SEXP *)data)[1];
    SEXP T_size = ((SEXP *)data)[2];
    SEXP log = ((SEXP *)data)[3];
    // Convert arguments to c types.
    PROTECT(atom_domain);
    PROTECT(size);
    PROTECT(T_size);
    PROTECT(log);

    char * c_T_size = rt_to_string(T_size);
    AnyDomain * c_atom_domain = sexp_to_anydomainptr(atom_domain);
    AnyObject * c_size = sexp_to_anyobjectptr_temp(size, T_size);

    // Call library function.
    FfiResult_____AnyDomain _result = opendp_domains__vector_domain(c_atom_domain, c_size);

    UNPROTECT(4);
    if(_result.tag == Err_____AnyDomain)
        return(extract_error(_result.err));
    AnyDomain* _return_value = _result.ok;
    return(anydomainptr_to_sexp(_return_value, log));
}

SEXP domains__vector_domain(
    SEXP atom_domain, SEXP size, SEXP T_size, SEXP log
) {
    SEXP args[] = {atom_domain, size, T_size, log};
    return opendp_with_scope(domains__vector_domain_exec, args);
}

