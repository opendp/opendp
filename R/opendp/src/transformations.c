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


static SEXP transformations__choose_branching_factor_exec(void *data) {
    SEXP size_guess = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(size_guess);
    PROTECT(log);

    uint32_t c_size_guess = (unsigned int)Rf_asInteger(size_guess);

    // Call library function.
    uint32_t _result = opendp_transformations__choose_branching_factor(c_size_guess);

    UNPROTECT(2);
    return(ScalarInteger((int)_result));
}

SEXP transformations__choose_branching_factor(
    SEXP size_guess, SEXP log
) {
    SEXP args[] = {size_guess, log};
    return opendp_with_scope(transformations__choose_branching_factor_exec, args);
}


static SEXP transformations__make_b_ary_tree_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP output_metric = ((SEXP *)data)[2];
    SEXP leaf_count = ((SEXP *)data)[3];
    SEXP branching_factor = ((SEXP *)data)[4];
    SEXP log = ((SEXP *)data)[5];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(output_metric);
    PROTECT(leaf_count);
    PROTECT(branching_factor);
    PROTECT(log);

    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    AnyMetric * c_output_metric = sexp_to_anymetricptr(output_metric);
    uint32_t c_leaf_count = (unsigned int)Rf_asInteger(leaf_count);
    uint32_t c_branching_factor = (unsigned int)Rf_asInteger(branching_factor);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_b_ary_tree(c_input_domain, c_input_metric, c_output_metric, c_leaf_count, c_branching_factor);

    UNPROTECT(6);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_b_ary_tree(
    SEXP input_domain, SEXP input_metric, SEXP output_metric, SEXP leaf_count, SEXP branching_factor, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, output_metric, leaf_count, branching_factor, log};
    return opendp_with_scope(transformations__make_b_ary_tree_exec, args);
}


static SEXP transformations__make_cast_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP TOA = ((SEXP *)data)[2];
    SEXP log = ((SEXP *)data)[3];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(TOA);
    PROTECT(log);

    char * c_TOA = rt_to_string(TOA);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_cast(c_input_domain, c_input_metric, c_TOA);

    UNPROTECT(4);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_cast(
    SEXP input_domain, SEXP input_metric, SEXP TOA, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, TOA, log};
    return opendp_with_scope(transformations__make_cast_exec, args);
}


static SEXP transformations__make_cast_default_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP TOA = ((SEXP *)data)[2];
    SEXP TIA = ((SEXP *)data)[3];
    SEXP M = ((SEXP *)data)[4];
    SEXP log = ((SEXP *)data)[5];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(TOA);
    PROTECT(TIA);
    PROTECT(M);
    PROTECT(log);

    char * c_TOA = rt_to_string(TOA);
    char * c_TIA = rt_to_string(TIA);
    char * c_M = rt_to_string(M);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_cast_default(c_input_domain, c_input_metric, c_TOA);

    UNPROTECT(6);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_cast_default(
    SEXP input_domain, SEXP input_metric, SEXP TOA, SEXP TIA, SEXP M, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, TOA, TIA, M, log};
    return opendp_with_scope(transformations__make_cast_default_exec, args);
}


static SEXP transformations__make_cast_inherent_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP TOA = ((SEXP *)data)[2];
    SEXP log = ((SEXP *)data)[3];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(TOA);
    PROTECT(log);

    char * c_TOA = rt_to_string(TOA);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_cast_inherent(c_input_domain, c_input_metric, c_TOA);

    UNPROTECT(4);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_cast_inherent(
    SEXP input_domain, SEXP input_metric, SEXP TOA, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, TOA, log};
    return opendp_with_scope(transformations__make_cast_inherent_exec, args);
}


static SEXP transformations__make_cdf_exec(void *data) {
    SEXP TA = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(TA);
    PROTECT(log);

    char * c_TA = rt_to_string(TA);

    // Call library function.
    FfiResult_____AnyFunction _result = opendp_transformations__make_cdf(c_TA);

    UNPROTECT(2);
    if(_result.tag == Err_____AnyFunction)
        return(extract_error(_result.err));
    AnyFunction* _return_value = _result.ok;
    return(anyfunctionptr_to_sexp(_return_value, log));
}

SEXP transformations__make_cdf(
    SEXP TA, SEXP log
) {
    SEXP args[] = {TA, log};
    return opendp_with_scope(transformations__make_cdf_exec, args);
}


static SEXP transformations__make_clamp_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP bounds = ((SEXP *)data)[2];
    SEXP TA = ((SEXP *)data)[3];
    SEXP T_bounds = ((SEXP *)data)[4];
    SEXP log = ((SEXP *)data)[5];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(bounds);
    PROTECT(TA);
    PROTECT(T_bounds);
    PROTECT(log);

    char * c_TA = rt_to_string(TA);
    char * c_T_bounds = rt_to_string(T_bounds);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    AnyObject * c_bounds = sexp_to_anyobjectptr_temp(bounds, T_bounds);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_clamp(c_input_domain, c_input_metric, c_bounds);

    UNPROTECT(6);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_clamp(
    SEXP input_domain, SEXP input_metric, SEXP bounds, SEXP TA, SEXP T_bounds, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, bounds, TA, T_bounds, log};
    return opendp_with_scope(transformations__make_clamp_exec, args);
}


static SEXP transformations__make_consistent_b_ary_tree_exec(void *data) {
    SEXP branching_factor = ((SEXP *)data)[0];
    SEXP TIA = ((SEXP *)data)[1];
    SEXP TOA = ((SEXP *)data)[2];
    SEXP log = ((SEXP *)data)[3];
    // Convert arguments to c types.
    PROTECT(branching_factor);
    PROTECT(TIA);
    PROTECT(TOA);
    PROTECT(log);

    char * c_TIA = rt_to_string(TIA);
    char * c_TOA = rt_to_string(TOA);
    uint32_t c_branching_factor = (unsigned int)Rf_asInteger(branching_factor);

    // Call library function.
    FfiResult_____AnyFunction _result = opendp_transformations__make_consistent_b_ary_tree(c_branching_factor, c_TIA, c_TOA);

    UNPROTECT(4);
    if(_result.tag == Err_____AnyFunction)
        return(extract_error(_result.err));
    AnyFunction* _return_value = _result.ok;
    return(anyfunctionptr_to_sexp(_return_value, log));
}

SEXP transformations__make_consistent_b_ary_tree(
    SEXP branching_factor, SEXP TIA, SEXP TOA, SEXP log
) {
    SEXP args[] = {branching_factor, TIA, TOA, log};
    return opendp_with_scope(transformations__make_consistent_b_ary_tree_exec, args);
}


static SEXP transformations__make_count_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP TO = ((SEXP *)data)[2];
    SEXP log = ((SEXP *)data)[3];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(TO);
    PROTECT(log);

    char * c_TO = rt_to_string(TO);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_count(c_input_domain, c_input_metric, c_TO);

    UNPROTECT(4);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_count(
    SEXP input_domain, SEXP input_metric, SEXP TO, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, TO, log};
    return opendp_with_scope(transformations__make_count_exec, args);
}


static SEXP transformations__make_count_by_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP TV = ((SEXP *)data)[2];
    SEXP log = ((SEXP *)data)[3];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(TV);
    PROTECT(log);

    char * c_TV = rt_to_string(TV);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_count_by(c_input_domain, c_input_metric, c_TV);

    UNPROTECT(4);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_count_by(
    SEXP input_domain, SEXP input_metric, SEXP TV, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, TV, log};
    return opendp_with_scope(transformations__make_count_by_exec, args);
}


static SEXP transformations__make_count_by_categories_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP categories = ((SEXP *)data)[2];
    SEXP null_category = ((SEXP *)data)[3];
    SEXP MO = ((SEXP *)data)[4];
    SEXP TOA = ((SEXP *)data)[5];
    SEXP TIA = ((SEXP *)data)[6];
    SEXP T_categories = ((SEXP *)data)[7];
    SEXP log = ((SEXP *)data)[8];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(categories);
    PROTECT(null_category);
    PROTECT(MO);
    PROTECT(TOA);
    PROTECT(TIA);
    PROTECT(T_categories);
    PROTECT(log);

    char * c_MO = rt_to_string(MO);
    char * c_TOA = rt_to_string(TOA);
    char * c_TIA = rt_to_string(TIA);
    char * c_T_categories = rt_to_string(T_categories);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    AnyObject * c_categories = sexp_to_anyobjectptr_temp(categories, T_categories);
    bool c_null_category = asLogical(null_category);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_count_by_categories(c_input_domain, c_input_metric, c_categories, c_null_category, c_MO, c_TOA);

    UNPROTECT(9);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_count_by_categories(
    SEXP input_domain, SEXP input_metric, SEXP categories, SEXP null_category, SEXP MO, SEXP TOA, SEXP TIA, SEXP T_categories, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, categories, null_category, MO, TOA, TIA, T_categories, log};
    return opendp_with_scope(transformations__make_count_by_categories_exec, args);
}


static SEXP transformations__make_count_distinct_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP TO = ((SEXP *)data)[2];
    SEXP log = ((SEXP *)data)[3];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(TO);
    PROTECT(log);

    char * c_TO = rt_to_string(TO);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_count_distinct(c_input_domain, c_input_metric, c_TO);

    UNPROTECT(4);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_count_distinct(
    SEXP input_domain, SEXP input_metric, SEXP TO, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, TO, log};
    return opendp_with_scope(transformations__make_count_distinct_exec, args);
}


static SEXP transformations__make_drop_null_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP log = ((SEXP *)data)[2];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(log);

    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_drop_null(c_input_domain, c_input_metric);

    UNPROTECT(3);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_drop_null(
    SEXP input_domain, SEXP input_metric, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, log};
    return opendp_with_scope(transformations__make_drop_null_exec, args);
}


static SEXP transformations__make_find_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP categories = ((SEXP *)data)[2];
    SEXP TIA = ((SEXP *)data)[3];
    SEXP T_categories = ((SEXP *)data)[4];
    SEXP log = ((SEXP *)data)[5];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(categories);
    PROTECT(TIA);
    PROTECT(T_categories);
    PROTECT(log);

    char * c_TIA = rt_to_string(TIA);
    char * c_T_categories = rt_to_string(T_categories);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    AnyObject * c_categories = sexp_to_anyobjectptr_temp(categories, T_categories);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_find(c_input_domain, c_input_metric, c_categories);

    UNPROTECT(6);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_find(
    SEXP input_domain, SEXP input_metric, SEXP categories, SEXP TIA, SEXP T_categories, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, categories, TIA, T_categories, log};
    return opendp_with_scope(transformations__make_find_exec, args);
}


static SEXP transformations__make_find_bin_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP edges = ((SEXP *)data)[2];
    SEXP TIA = ((SEXP *)data)[3];
    SEXP T_edges = ((SEXP *)data)[4];
    SEXP log = ((SEXP *)data)[5];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(edges);
    PROTECT(TIA);
    PROTECT(T_edges);
    PROTECT(log);

    char * c_TIA = rt_to_string(TIA);
    char * c_T_edges = rt_to_string(T_edges);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    AnyObject * c_edges = sexp_to_anyobjectptr_temp(edges, T_edges);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_find_bin(c_input_domain, c_input_metric, c_edges);

    UNPROTECT(6);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_find_bin(
    SEXP input_domain, SEXP input_metric, SEXP edges, SEXP TIA, SEXP T_edges, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, edges, TIA, T_edges, log};
    return opendp_with_scope(transformations__make_find_bin_exec, args);
}


static SEXP transformations__make_identity_exec(void *data) {
    SEXP domain = ((SEXP *)data)[0];
    SEXP metric = ((SEXP *)data)[1];
    SEXP log = ((SEXP *)data)[2];
    // Convert arguments to c types.
    PROTECT(domain);
    PROTECT(metric);
    PROTECT(log);

    AnyDomain * c_domain = sexp_to_anydomainptr(domain);
    AnyMetric * c_metric = sexp_to_anymetricptr(metric);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_identity(c_domain, c_metric);

    UNPROTECT(3);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_identity(
    SEXP domain, SEXP metric, SEXP log
) {
    SEXP args[] = {domain, metric, log};
    return opendp_with_scope(transformations__make_identity_exec, args);
}


static SEXP transformations__make_impute_constant_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP constant = ((SEXP *)data)[2];
    SEXP T_constant = ((SEXP *)data)[3];
    SEXP log = ((SEXP *)data)[4];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(constant);
    PROTECT(T_constant);
    PROTECT(log);

    char * c_T_constant = rt_to_string(T_constant);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    AnyObject * c_constant = sexp_to_anyobjectptr_temp(constant, T_constant);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_impute_constant(c_input_domain, c_input_metric, c_constant);

    UNPROTECT(5);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_impute_constant(
    SEXP input_domain, SEXP input_metric, SEXP constant, SEXP T_constant, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, constant, T_constant, log};
    return opendp_with_scope(transformations__make_impute_constant_exec, args);
}


static SEXP transformations__make_impute_uniform_float_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP bounds = ((SEXP *)data)[2];
    SEXP TA = ((SEXP *)data)[3];
    SEXP T_bounds = ((SEXP *)data)[4];
    SEXP log = ((SEXP *)data)[5];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(bounds);
    PROTECT(TA);
    PROTECT(T_bounds);
    PROTECT(log);

    char * c_TA = rt_to_string(TA);
    char * c_T_bounds = rt_to_string(T_bounds);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    AnyObject * c_bounds = sexp_to_anyobjectptr_temp(bounds, T_bounds);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_impute_uniform_float(c_input_domain, c_input_metric, c_bounds);

    UNPROTECT(6);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_impute_uniform_float(
    SEXP input_domain, SEXP input_metric, SEXP bounds, SEXP TA, SEXP T_bounds, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, bounds, TA, T_bounds, log};
    return opendp_with_scope(transformations__make_impute_uniform_float_exec, args);
}


static SEXP transformations__make_index_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP categories = ((SEXP *)data)[2];
    SEXP null = ((SEXP *)data)[3];
    SEXP TOA = ((SEXP *)data)[4];
    SEXP T_categories = ((SEXP *)data)[5];
    SEXP log = ((SEXP *)data)[6];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(categories);
    PROTECT(null);
    PROTECT(TOA);
    PROTECT(T_categories);
    PROTECT(log);

    char * c_TOA = rt_to_string(TOA);
    char * c_T_categories = rt_to_string(T_categories);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    AnyObject * c_categories = sexp_to_anyobjectptr_temp(categories, T_categories);
    AnyObject * c_null = sexp_to_anyobjectptr_temp(null, TOA);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_index(c_input_domain, c_input_metric, c_categories, c_null, c_TOA);

    UNPROTECT(7);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_index(
    SEXP input_domain, SEXP input_metric, SEXP categories, SEXP null, SEXP TOA, SEXP T_categories, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, categories, null, TOA, T_categories, log};
    return opendp_with_scope(transformations__make_index_exec, args);
}


static SEXP transformations__make_is_equal_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP value = ((SEXP *)data)[2];
    SEXP TIA = ((SEXP *)data)[3];
    SEXP M = ((SEXP *)data)[4];
    SEXP log = ((SEXP *)data)[5];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(value);
    PROTECT(TIA);
    PROTECT(M);
    PROTECT(log);

    char * c_TIA = rt_to_string(TIA);
    char * c_M = rt_to_string(M);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    AnyObject * c_value = sexp_to_anyobjectptr_temp(value, TIA);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_is_equal(c_input_domain, c_input_metric, c_value);

    UNPROTECT(6);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_is_equal(
    SEXP input_domain, SEXP input_metric, SEXP value, SEXP TIA, SEXP M, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, value, TIA, M, log};
    return opendp_with_scope(transformations__make_is_equal_exec, args);
}


static SEXP transformations__make_is_null_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP log = ((SEXP *)data)[2];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(log);

    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_is_null(c_input_domain, c_input_metric);

    UNPROTECT(3);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_is_null(
    SEXP input_domain, SEXP input_metric, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, log};
    return opendp_with_scope(transformations__make_is_null_exec, args);
}


static SEXP transformations__make_lipschitz_float_mul_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP constant = ((SEXP *)data)[2];
    SEXP bounds = ((SEXP *)data)[3];
    SEXP TA = ((SEXP *)data)[4];
    SEXP T_bounds = ((SEXP *)data)[5];
    SEXP log = ((SEXP *)data)[6];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(constant);
    PROTECT(bounds);
    PROTECT(TA);
    PROTECT(T_bounds);
    PROTECT(log);

    char * c_TA = rt_to_string(TA);
    char * c_T_bounds = rt_to_string(T_bounds);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    void * c_constant = sexp_to_voidptr(constant, TA);
    AnyObject * c_bounds = sexp_to_anyobjectptr_temp(bounds, T_bounds);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_lipschitz_float_mul(c_input_domain, c_input_metric, c_constant, c_bounds);

    UNPROTECT(7);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_lipschitz_float_mul(
    SEXP input_domain, SEXP input_metric, SEXP constant, SEXP bounds, SEXP TA, SEXP T_bounds, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, constant, bounds, TA, T_bounds, log};
    return opendp_with_scope(transformations__make_lipschitz_float_mul_exec, args);
}


static SEXP transformations__make_mean_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP log = ((SEXP *)data)[2];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(log);

    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_mean(c_input_domain, c_input_metric);

    UNPROTECT(3);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_mean(
    SEXP input_domain, SEXP input_metric, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, log};
    return opendp_with_scope(transformations__make_mean_exec, args);
}


static SEXP transformations__make_metric_bounded_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP log = ((SEXP *)data)[2];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(log);

    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_metric_bounded(c_input_domain, c_input_metric);

    UNPROTECT(3);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_metric_bounded(
    SEXP input_domain, SEXP input_metric, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, log};
    return opendp_with_scope(transformations__make_metric_bounded_exec, args);
}


static SEXP transformations__make_metric_unbounded_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP log = ((SEXP *)data)[2];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(log);

    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_metric_unbounded(c_input_domain, c_input_metric);

    UNPROTECT(3);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_metric_unbounded(
    SEXP input_domain, SEXP input_metric, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, log};
    return opendp_with_scope(transformations__make_metric_unbounded_exec, args);
}


static SEXP transformations__make_ordered_random_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP log = ((SEXP *)data)[2];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(log);

    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_ordered_random(c_input_domain, c_input_metric);

    UNPROTECT(3);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_ordered_random(
    SEXP input_domain, SEXP input_metric, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, log};
    return opendp_with_scope(transformations__make_ordered_random_exec, args);
}


static SEXP transformations__make_quantile_score_candidates_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP candidates = ((SEXP *)data)[2];
    SEXP alpha = ((SEXP *)data)[3];
    SEXP TIA = ((SEXP *)data)[4];
    SEXP T_candidates = ((SEXP *)data)[5];
    SEXP log = ((SEXP *)data)[6];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(candidates);
    PROTECT(alpha);
    PROTECT(TIA);
    PROTECT(T_candidates);
    PROTECT(log);

    char * c_TIA = rt_to_string(TIA);
    char * c_T_candidates = rt_to_string(T_candidates);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    AnyObject * c_candidates = sexp_to_anyobjectptr_temp(candidates, T_candidates);
    double c_alpha = Rf_asReal(alpha);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_quantile_score_candidates(c_input_domain, c_input_metric, c_candidates, c_alpha);

    UNPROTECT(7);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_quantile_score_candidates(
    SEXP input_domain, SEXP input_metric, SEXP candidates, SEXP alpha, SEXP TIA, SEXP T_candidates, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, candidates, alpha, TIA, T_candidates, log};
    return opendp_with_scope(transformations__make_quantile_score_candidates_exec, args);
}


static SEXP transformations__make_quantiles_from_counts_exec(void *data) {
    SEXP bin_edges = ((SEXP *)data)[0];
    SEXP alphas = ((SEXP *)data)[1];
    SEXP interpolation = ((SEXP *)data)[2];
    SEXP TA = ((SEXP *)data)[3];
    SEXP F = ((SEXP *)data)[4];
    SEXP T_bin_edges = ((SEXP *)data)[5];
    SEXP T_alphas = ((SEXP *)data)[6];
    SEXP log = ((SEXP *)data)[7];
    // Convert arguments to c types.
    PROTECT(bin_edges);
    PROTECT(alphas);
    PROTECT(interpolation);
    PROTECT(TA);
    PROTECT(F);
    PROTECT(T_bin_edges);
    PROTECT(T_alphas);
    PROTECT(log);

    char * c_TA = rt_to_string(TA);
    char * c_F = rt_to_string(F);
    char * c_T_bin_edges = rt_to_string(T_bin_edges);
    char * c_T_alphas = rt_to_string(T_alphas);
    AnyObject * c_bin_edges = sexp_to_anyobjectptr_temp(bin_edges, T_bin_edges);
    AnyObject * c_alphas = sexp_to_anyobjectptr_temp(alphas, T_alphas);
    char * c_interpolation = (char *)CHAR(STRING_ELT(interpolation, 0));

    // Call library function.
    FfiResult_____AnyFunction _result = opendp_transformations__make_quantiles_from_counts(c_bin_edges, c_alphas, c_interpolation, c_TA, c_F);

    UNPROTECT(8);
    if(_result.tag == Err_____AnyFunction)
        return(extract_error(_result.err));
    AnyFunction* _return_value = _result.ok;
    return(anyfunctionptr_to_sexp(_return_value, log));
}

SEXP transformations__make_quantiles_from_counts(
    SEXP bin_edges, SEXP alphas, SEXP interpolation, SEXP TA, SEXP F, SEXP T_bin_edges, SEXP T_alphas, SEXP log
) {
    SEXP args[] = {bin_edges, alphas, interpolation, TA, F, T_bin_edges, T_alphas, log};
    return opendp_with_scope(transformations__make_quantiles_from_counts_exec, args);
}


static SEXP transformations__make_resize_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP size = ((SEXP *)data)[2];
    SEXP constant = ((SEXP *)data)[3];
    SEXP MO = ((SEXP *)data)[4];
    SEXP T_constant = ((SEXP *)data)[5];
    SEXP log = ((SEXP *)data)[6];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(size);
    PROTECT(constant);
    PROTECT(MO);
    PROTECT(T_constant);
    PROTECT(log);

    char * c_MO = rt_to_string(MO);
    char * c_T_constant = rt_to_string(T_constant);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    size_t c_size = (size_t)Rf_asInteger(size);
    AnyObject * c_constant = sexp_to_anyobjectptr_temp(constant, T_constant);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_resize(c_input_domain, c_input_metric, c_size, c_constant, c_MO);

    UNPROTECT(7);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_resize(
    SEXP input_domain, SEXP input_metric, SEXP size, SEXP constant, SEXP MO, SEXP T_constant, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, size, constant, MO, T_constant, log};
    return opendp_with_scope(transformations__make_resize_exec, args);
}


static SEXP transformations__make_sum_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP log = ((SEXP *)data)[2];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(log);

    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_sum(c_input_domain, c_input_metric);

    UNPROTECT(3);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_sum(
    SEXP input_domain, SEXP input_metric, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, log};
    return opendp_with_scope(transformations__make_sum_exec, args);
}


static SEXP transformations__make_sum_of_squared_deviations_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP S = ((SEXP *)data)[2];
    SEXP T = ((SEXP *)data)[3];
    SEXP log = ((SEXP *)data)[4];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(S);
    PROTECT(T);
    PROTECT(log);

    char * c_S = rt_to_string(S);
    char * c_T = rt_to_string(T);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_sum_of_squared_deviations(c_input_domain, c_input_metric, c_S);

    UNPROTECT(5);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_sum_of_squared_deviations(
    SEXP input_domain, SEXP input_metric, SEXP S, SEXP T, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, S, T, log};
    return opendp_with_scope(transformations__make_sum_of_squared_deviations_exec, args);
}


static SEXP transformations__make_unordered_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP log = ((SEXP *)data)[2];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(log);

    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_unordered(c_input_domain, c_input_metric);

    UNPROTECT(3);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_unordered(
    SEXP input_domain, SEXP input_metric, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, log};
    return opendp_with_scope(transformations__make_unordered_exec, args);
}


static SEXP transformations__make_user_transformation_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP output_domain = ((SEXP *)data)[2];
    SEXP output_metric = ((SEXP *)data)[3];
    SEXP function = ((SEXP *)data)[4];
    SEXP stability_map = ((SEXP *)data)[5];
    SEXP T_function = ((SEXP *)data)[6];
    SEXP T_stability_map = ((SEXP *)data)[7];
    SEXP log = ((SEXP *)data)[8];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(output_domain);
    PROTECT(output_metric);
    PROTECT(function);
    PROTECT(stability_map);
    PROTECT(T_function);
    PROTECT(T_stability_map);
    PROTECT(log);

    char * c_T_function = rt_to_string(T_function);
    char * c_T_stability_map = rt_to_string(T_stability_map);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    AnyDomain * c_output_domain = sexp_to_anydomainptr(output_domain);
    AnyMetric * c_output_metric = sexp_to_anymetricptr(output_metric);
    CallbackFn c_function = sexp_to_callbackfn(function, c_T_function);
    CallbackFn c_stability_map = sexp_to_callbackfn(stability_map, c_T_stability_map);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_user_transformation(c_input_domain, c_input_metric, c_output_domain, c_output_metric, &c_function, &c_stability_map);

    UNPROTECT(9);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_user_transformation(
    SEXP input_domain, SEXP input_metric, SEXP output_domain, SEXP output_metric, SEXP function, SEXP stability_map, SEXP T_function, SEXP T_stability_map, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, output_domain, output_metric, function, stability_map, T_function, T_stability_map, log};
    return opendp_with_scope(transformations__make_user_transformation_exec, args);
}


static SEXP transformations__make_variance_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP ddof = ((SEXP *)data)[2];
    SEXP S = ((SEXP *)data)[3];
    SEXP T = ((SEXP *)data)[4];
    SEXP log = ((SEXP *)data)[5];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(ddof);
    PROTECT(S);
    PROTECT(T);
    PROTECT(log);

    char * c_S = rt_to_string(S);
    char * c_T = rt_to_string(T);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    size_t c_ddof = (size_t)Rf_asInteger(ddof);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_transformations__make_variance(c_input_domain, c_input_metric, c_ddof, c_S);

    UNPROTECT(6);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP transformations__make_variance(
    SEXP input_domain, SEXP input_metric, SEXP ddof, SEXP S, SEXP T, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, ddof, S, T, log};
    return opendp_with_scope(transformations__make_variance_exec, args);
}

